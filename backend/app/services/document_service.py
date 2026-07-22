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


class DocumentService:
    """文档管理服务"""

    def __init__(self):
        self.documents_dir = settings.documents_dir
        self.meta_file = os.path.join(self.documents_dir, "_metadata.json")
        os.makedirs(self.documents_dir, exist_ok=True)
        self._ensure_meta()

        self.processor = DocumentProcessor()
        self.splitter = KnowledgeTextSplitter(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
        )
        embed_model = get_embed_model()
        self.index_manager = IndexManager(embed_model)
        self.file_utils = FileUtils()

    def _ensure_meta(self):
        """确保元数据文件存在"""
        if not os.path.exists(self.meta_file):
            self._save_meta({"documents": {}, "categories": {}, "versions": {}})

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

    def get_categories(self) -> list:
        """获取分类目录列表"""
        meta = self._load_meta()
        cats = meta.get("categories", {})
        result = []
        for cat_id, cat in cats.items():
            result.append({
                "id": cat_id,
                "name": cat.get("name", ""),
                "parent_id": cat.get("parent_id"),
                "description": cat.get("description", ""),
                "children": [],
            })
        # 构建树形结构
        tree = []
        cat_map = {c["id"]: c for c in result}
        for c in result:
            if c["parent_id"] and c["parent_id"] in cat_map:
                cat_map[c["parent_id"]]["children"].append(c)
            else:
                tree.append(c)
        return tree

    def create_category(self, name: str, parent_id: str = None,
                        description: str = "") -> dict:
        """创建分类目录"""
        meta = self._load_meta()
        cat_id = f"cat_{uuid.uuid4().hex[:8]}"
        meta.setdefault("categories", {})[cat_id] = {
            "name": name,
            "parent_id": parent_id,
            "description": description,
            "created_at": datetime.now().isoformat(),
        }
        self._save_meta(meta)
        return {"id": cat_id, "name": name, "parent_id": parent_id, "description": description}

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
                      is_archived: bool = None, keyword: str = None) -> dict:
        """获取文档列表（分页 + 筛选）"""
        meta = self._load_meta()
        docs = list(meta.get("documents", {}).values())

        # 筛选
        if category_id:
            docs = [d for d in docs if d.get("category_id") == category_id]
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
            cat_id = d.get("category_id", "")
            if cat_id in cats:
                d["category_name"] = cats[cat_id].get("name", "")
            else:
                d["category_name"] = "未分类"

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
        cat_id = doc.get("category_id", "")
        doc["category_name"] = cats.get(cat_id, {}).get("name", "") if cat_id in cats else "未分类"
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
            doc["category_id"] = updates["category_id"]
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
