"""文档管理服务 - 上传、解析、切片、索引全流程"""

import os
import uuid
import shutil
import json
from datetime import datetime
from typing import List, Optional
from pathlib import Path

from app.config import settings
from app.core.document_processor import DocumentProcessor
from app.core.text_splitter import KnowledgeTextSplitter
from app.core.index_manager import IndexManager
from llama_index.core import Document as LlamaDocument
from app.core.llama_index_setup import get_embed_model
from app.utils.file_utils import FileUtils
from app.services.settings_service import SettingsService


class DocumentService:
    """文档管理服务"""

    def __init__(self):
        self.documents_dir = settings.documents_dir
        self.meta_file = os.path.join(self.documents_dir, "_metadata.json")
        os.makedirs(self.documents_dir, exist_ok=True)
        self._ensure_meta()

        self.processor = DocumentProcessor()
        # 切片参数从系统设置读取，保存后立即对新上传文档生效
        settings_service = SettingsService()
        chunk_size = settings_service.get_setting("chunking", "chunk_size", settings.chunk_size)
        chunk_overlap = settings_service.get_setting("chunking", "chunk_overlap", settings.chunk_overlap)
        self.splitter = KnowledgeTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )
        embed_model = get_embed_model()
        self.index_manager = IndexManager(embed_model)
        self.file_utils = FileUtils()

    DEFAULT_CATEGORY_ID = "default"

    def _ensure_meta(self):
        """确保元数据文件存在，且默认分类始终可见"""
        if not os.path.exists(self.meta_file):
            self._save_meta({"documents": {}, "categories": {}, "versions": {}})

        meta = self._load_meta()
        cats = meta.setdefault("categories", {})
        if self.DEFAULT_CATEGORY_ID not in cats:
            # 上传时 category_id 默认为 default，若不建档则列表里会显示"未分类"、
            # 下拉框里也选不到，无法把文档移回来
            cats[self.DEFAULT_CATEGORY_ID] = {
                "name": "默认分类",
                "parent_id": None,
                "description": "未指定分类的文档默认归入此处",
                "created_at": datetime.now().isoformat(),
            }
            self._save_meta(meta)

    def _load_meta(self) -> dict:
        try:
            with open(self.meta_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return {"documents": {}, "categories": {}, "versions": {}}

    def _save_meta(self, data: dict):
        with open(self.meta_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    # ===== 分类管理 =====

    def _build_category_nodes(self, meta: dict) -> dict:
        """构造 cat_id -> 节点 的映射，节点含直属/累计文档数"""
        cats = meta.get("categories", {})
        docs = list(meta.get("documents", {}).values())

        direct_count = {}
        for d in docs:
            cid = d.get("category_id") or self.DEFAULT_CATEGORY_ID
            direct_count[cid] = direct_count.get(cid, 0) + 1

        nodes = {}
        for cat_id, cat in cats.items():
            parent_id = cat.get("parent_id")
            # 父分类已被删除时挂回顶层，避免节点丢失
            if parent_id and parent_id not in cats:
                parent_id = None
            nodes[cat_id] = {
                "id": cat_id,
                "name": cat.get("name", ""),
                "parent_id": parent_id,
                "description": cat.get("description", ""),
                "created_at": cat.get("created_at", ""),
                "is_default": cat_id == self.DEFAULT_CATEGORY_ID,
                "doc_count": direct_count.get(cat_id, 0),
                "total_doc_count": direct_count.get(cat_id, 0),
                "children": [],
            }
        return nodes

    def get_categories(self) -> list:
        """获取分类目录树（含文档数统计）"""
        meta = self._load_meta()
        nodes = self._build_category_nodes(meta)

        tree = []
        for node in nodes.values():
            parent = nodes.get(node["parent_id"]) if node["parent_id"] else None
            if parent:
                parent["children"].append(node)
            else:
                tree.append(node)

        # 自底向上累加子孙文档数
        def accumulate(node):
            total = node["doc_count"]
            for child in node["children"]:
                total += accumulate(child)
            node["total_doc_count"] = total
            return total

        for root in tree:
            accumulate(root)

        tree.sort(key=lambda c: (not c["is_default"], c.get("created_at", "")))
        return tree

    def get_category(self, cat_id: str) -> Optional[dict]:
        """获取单个分类（含直属子分类与祖先路径）"""
        meta = self._load_meta()
        if cat_id not in meta.get("categories", {}):
            return None

        nodes = self._build_category_nodes(meta)

        # 累计文档数：自身 + 全部子孙
        children_map = {}
        for node in nodes.values():
            if node["parent_id"]:
                children_map.setdefault(node["parent_id"], []).append(node)

        def total_of(cid):
            total = nodes[cid]["doc_count"]
            for child in children_map.get(cid, []):
                total += total_of(child["id"])
            return total

        for node in nodes.values():
            node["total_doc_count"] = total_of(node["id"])

        current = dict(nodes[cat_id])
        current["children"] = [dict(c) for c in children_map.get(cat_id, [])]
        current["children"].sort(key=lambda c: c.get("created_at", ""))

        # 面包屑路径（根 -> 当前）
        path = []
        cursor = nodes[cat_id]
        seen = set()
        while cursor and cursor["id"] not in seen:
            seen.add(cursor["id"])
            path.insert(0, {"id": cursor["id"], "name": cursor["name"]})
            cursor = nodes.get(cursor["parent_id"]) if cursor["parent_id"] else None
        current["path"] = path
        return current

    def _descendant_ids(self, cats: dict, cat_id: str) -> list:
        """收集某分类的全部子孙分类 ID"""
        children_map = {}
        for cid, cat in cats.items():
            pid = cat.get("parent_id")
            if pid:
                children_map.setdefault(pid, []).append(cid)

        result = []
        stack = list(children_map.get(cat_id, []))
        while stack:
            cid = stack.pop()
            if cid in result:
                continue
            result.append(cid)
            stack.extend(children_map.get(cid, []))
        return result

    def create_category(self, name: str, parent_id: str = None,
                        description: str = "") -> dict:
        """创建分类目录"""
        name = (name or "").strip()
        if not name:
            raise ValueError("分类名称不能为空")

        meta = self._load_meta()
        cats = meta.setdefault("categories", {})
        if parent_id and parent_id not in cats:
            raise ValueError("父分类不存在")

        cat_id = f"cat_{uuid.uuid4().hex[:8]}"
        cats[cat_id] = {
            "name": name,
            "parent_id": parent_id,
            "description": description,
            "created_at": datetime.now().isoformat(),
        }
        self._save_meta(meta)
        return {"id": cat_id, "name": name, "parent_id": parent_id, "description": description}

    def update_category(self, cat_id: str, name: str = None,
                        description: str = None,
                        parent_id: str = None,
                        change_parent: bool = False) -> Optional[dict]:
        """更新分类。change_parent 为真时才改动父级（parent_id=None 表示移到顶层）"""
        meta = self._load_meta()
        cats = meta.get("categories", {})
        if cat_id not in cats:
            return None

        if cat_id == self.DEFAULT_CATEGORY_ID and (name is not None or description is not None):
            raise ValueError("默认分类的名称和描述不可修改")

        if name is not None:
            name = name.strip()
            if not name:
                raise ValueError("分类名称不能为空")
            cats[cat_id]["name"] = name

        if description is not None:
            cats[cat_id]["description"] = description

        if change_parent:
            if cat_id == self.DEFAULT_CATEGORY_ID and parent_id:
                raise ValueError("默认分类必须保持在顶层")
            if parent_id:
                if parent_id not in cats:
                    raise ValueError("父分类不存在")
                if parent_id == cat_id:
                    raise ValueError("不能将分类移动到自身之下")
                if parent_id in self._descendant_ids(cats, cat_id):
                    raise ValueError("不能将分类移动到自己的子分类之下")
            cats[cat_id]["parent_id"] = parent_id

        cats[cat_id]["updated_at"] = datetime.now().isoformat()
        self._save_meta(meta)
        return {"id": cat_id, **cats[cat_id]}

    def delete_category(self, cat_id: str, move_to: str = None) -> dict:
        """删除分类及其子孙分类，其下文档迁移到 move_to（默认为默认分类）"""
        if cat_id == self.DEFAULT_CATEGORY_ID:
            raise ValueError("默认分类不可删除")

        meta = self._load_meta()
        cats = meta.get("categories", {})
        if cat_id not in cats:
            return None

        target = move_to or self.DEFAULT_CATEGORY_ID
        removing = [cat_id] + self._descendant_ids(cats, cat_id)
        if target in removing:
            raise ValueError("目标分类不能是被删除的分类或其子分类")
        if target not in cats:
            raise ValueError("目标分类不存在")

        # 迁移文档（含向量）
        moved = 0
        for doc in meta.get("documents", {}).values():
            src = doc.get("category_id") or self.DEFAULT_CATEGORY_ID
            if src in removing:
                self.index_manager.move_document(doc["id"], src, target)
                doc["category_id"] = target
                doc["updated_at"] = datetime.now().isoformat()
                moved += 1

        # 删除分类记录与其空集合
        for cid in removing:
            cats.pop(cid, None)
            self.index_manager.delete_collection(cid)

        self._save_meta(meta)
        return {
            "deleted_categories": len(removing),
            "moved_documents": moved,
            "move_to": target,
        }

    def move_documents(self, doc_ids: List[str], category_id: str) -> dict:
        """批量把文档移动到指定分类（同步迁移向量）"""
        meta = self._load_meta()
        cats = meta.get("categories", {})
        if category_id not in cats:
            raise ValueError("目标分类不存在")

        moved, skipped = [], []
        for doc_id in doc_ids:
            doc = meta.get("documents", {}).get(doc_id)
            if not doc:
                skipped.append(doc_id)
                continue
            src = doc.get("category_id") or self.DEFAULT_CATEGORY_ID
            if src == category_id:
                skipped.append(doc_id)
                continue
            self.index_manager.move_document(doc_id, src, category_id)
            doc["category_id"] = category_id
            doc["updated_at"] = datetime.now().isoformat()
            moved.append(doc.get("original_name", doc_id))

        self._save_meta(meta)
        return {"moved": moved, "moved_count": len(moved), "skipped_count": len(skipped)}

    # ===== 文档管理 =====

    def upload_document(self, file_obj, uploader: str = "",
                        category_id: str = "default",
                        tags: list = None) -> dict:
        """上传文档并自动处理"""
        # 保存文件
        doc_id = f"doc_{uuid.uuid4().hex[:12]}"
        original_name = file_obj.filename
        ext = os.path.splitext(original_name)[1].lower()
        file_type = ext.lstrip(".")

        # 检查格式
        if not DocumentProcessor.is_supported(original_name):
            raise ValueError(f"不支持的文件格式: {ext}")

        # 保存文件到版本目录
        version_dir = os.path.join(self.documents_dir, doc_id)
        os.makedirs(version_dir, exist_ok=True)
        file_path = os.path.join(version_dir, f"v1{ext}")
        with open(file_path, "wb") as f:
            content = file_obj.file.read()
            f.write(content)

        file_size = len(content)

        # 解析文档
        try:
            document = self.processor.load_document(file_path)
            document = LlamaDocument(text=self.processor.clean_text(document.text))
        except Exception as e:
            raise RuntimeError(f"文档解析失败: {e}")

        # 切片
        nodes = self.splitter.split_document(document)

        # 构建元数据
        now = datetime.now().isoformat()
        metadata = {
            "document_name": original_name,
            "document_id": doc_id,
            "file_type": file_type,
            "upload_time": now,
            "category": category_id,
        }

        # 写入索引
        chunk_count = self.index_manager.add_document(
            doc_id=doc_id,
            nodes=nodes,
            category=category_id,
            metadata_extra=metadata,
        )

        # 保存元数据
        meta = self._load_meta()
        meta["documents"][doc_id] = {
            "id": doc_id,
            "original_name": original_name,
            "filename": f"v1{ext}",
            "file_type": file_type,
            "file_size": file_size,
            "category_id": category_id,
            "tags": tags or [],
            "weight": 1.0,
            "version": 1,
            "is_archived": False,
            "uploader": uploader,
            "created_at": now,
            "updated_at": now,
            "chunk_count": chunk_count,
        }
        self._save_meta(meta)

        return {
            "id": doc_id,
            "filename": original_name,
            "status": "success",
            "message": f"文档上传成功，共 {chunk_count} 个切片",
            "chunk_count": chunk_count,
        }

    def get_documents(self, page: int = 1, page_size: int = 20,
                      category_id: str = None, file_type: str = None,
                      is_archived: bool = None, keyword: str = None,
                      include_children: bool = False) -> dict:
        """获取文档列表（分页 + 筛选）"""
        meta = self._load_meta()
        docs = list(meta.get("documents", {}).values())

        # 筛选
        if category_id:
            wanted = {category_id}
            if include_children:
                wanted.update(self._descendant_ids(meta.get("categories", {}), category_id))
            docs = [
                d for d in docs
                if (d.get("category_id") or self.DEFAULT_CATEGORY_ID) in wanted
            ]
        if file_type:
            docs = [d for d in docs if d.get("file_type") == file_type]
        if is_archived is not None:
            docs = [d for d in docs if d.get("is_archived", False) == is_archived]
        if keyword:
            docs = [d for d in docs if keyword.lower() in d.get("original_name", "").lower()]

        # 排序（最新在前）
        docs.sort(key=lambda d: d.get("created_at", ""), reverse=True)

        total = len(docs)
        start = (page - 1) * page_size
        end = start + page_size
        page_items = docs[start:end]

        # 补充分类名称
        cats = meta.get("categories", {})
        for d in page_items:
            cat_id = d.get("category_id") or self.DEFAULT_CATEGORY_ID
            d["category_name"] = cats.get(cat_id, {}).get("name", "未分类")

        return {
            "items": page_items,
            "total": total,
            "page": page,
            "page_size": page_size,
        }

    def get_document(self, doc_id: str) -> Optional[dict]:
        """获取文档详情"""
        meta = self._load_meta()
        doc = meta.get("documents", {}).get(doc_id)
        if not doc:
            return None
        cats = meta.get("categories", {})
        cat_id = doc.get("category_id") or self.DEFAULT_CATEGORY_ID
        doc["category_name"] = cats.get(cat_id, {}).get("name", "未分类")
        return doc

    def delete_document(self, doc_id: str) -> bool:
        """删除文档"""
        meta = self._load_meta()
        if doc_id not in meta.get("documents", {}):
            return False

        doc = meta["documents"][doc_id]
        category = doc.get("category_id", "default")

        # 删除索引
        self.index_manager.delete_document(doc_id, category)

        # 删除文件目录
        doc_dir = os.path.join(self.documents_dir, doc_id)
        if os.path.exists(doc_dir):
            shutil.rmtree(doc_dir)

        # 删除元数据
        del meta["documents"][doc_id]
        self._save_meta(meta)
        return True

    def update_document(self, doc_id: str, updates: dict) -> Optional[dict]:
        """更新文档信息"""
        meta = self._load_meta()
        if doc_id not in meta.get("documents", {}):
            return None
        doc = meta["documents"][doc_id]
        if "category_id" in updates:
            new_cat = updates["category_id"]
            if new_cat not in meta.get("categories", {}):
                raise ValueError("目标分类不存在")
            old_cat = doc.get("category_id") or self.DEFAULT_CATEGORY_ID
            if new_cat != old_cat:
                # 向量必须跟着分类走，否则检索仍会从旧分类命中
                self.index_manager.move_document(doc_id, old_cat, new_cat)
            doc["category_id"] = new_cat
        if "tags" in updates:
            doc["tags"] = updates["tags"]
        if "weight" in updates:
            doc["weight"] = updates["weight"]
        doc["updated_at"] = datetime.now().isoformat()
        self._save_meta(meta)
        return doc

    def set_archive(self, doc_id: str, archived: bool = True) -> Optional[dict]:
        """归档/恢复文档"""
        meta = self._load_meta()
        if doc_id not in meta.get("documents", {}):
            return None
        doc = meta["documents"][doc_id]
        doc["is_archived"] = archived
        doc["updated_at"] = datetime.now().isoformat()
        self._save_meta(meta)
        return doc

    # ===== 版本管理 =====

    def get_versions(self, doc_id: str) -> list:
        """获取文档历史版本"""
        meta = self._load_meta()
        doc = meta.get("documents", {}).get(doc_id)
        if not doc:
            return []
        doc_dir = os.path.join(self.documents_dir, doc_id)
        if not os.path.exists(doc_dir):
            return []
        files = sorted(os.listdir(doc_dir))
        versions = []
        for fname in files:
            if fname.startswith("v") and os.path.isfile(os.path.join(doc_dir, fname)):
                fpath = os.path.join(doc_dir, fname)
                stat = os.stat(fpath)
                ver_num = int(fname[1:].split(".")[0]) if fname[1].isdigit() else 1
                versions.append({
                    "version": ver_num,
                    "filename": fname,
                    "file_size": stat.st_size,
                    "created_at": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                })
        versions.sort(key=lambda v: v["version"], reverse=True)
        return versions

    def _get_next_version(self, doc_id: str) -> int:
        """获取下一个版本号"""
        meta = self._load_meta()
        doc = meta.get("documents", {}).get(doc_id, {})
        return doc.get("version", 0) + 1
