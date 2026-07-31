"""分类树工具 - 子孙展开与树摘要

检索按 Chroma Collection 隔离，每个分类节点（不论层级）对应一个独立集合，
向量层看不到父子关系。所以「指定一级分类要检索其整个子树」必须在传给检索器
之前把分类 ID 展开成「自身 + 全部子孙」。

本模块只读 _metadata.json，不加载 Embedding 模型、不连 Chroma，
避免问答链路为了展开分类去实例化重量级的 DocumentService。
"""

import os
import json
from typing import Dict, Iterable, List, Optional, Set

from app.config import settings

DEFAULT_CATEGORY_ID = "default"


def build_children_map(cats: Dict[str, dict]) -> Dict[str, List[str]]:
    """构造 parent_id -> [子分类 ID] 映射"""
    children_map: Dict[str, List[str]] = {}
    for cid, cat in cats.items():
        pid = (cat or {}).get("parent_id")
        if pid:
            children_map.setdefault(pid, []).append(cid)
    return children_map


def descendant_ids(cats: Dict[str, dict], cat_id: str) -> List[str]:
    """收集某分类的全部子孙分类 ID（不含自身）"""
    children_map = build_children_map(cats)

    result: List[str] = []
    seen: Set[str] = set()
    stack = list(children_map.get(cat_id, []))
    while stack:
        cid = stack.pop()
        if cid in seen:
            continue
        seen.add(cid)
        result.append(cid)
        stack.extend(children_map.get(cid, []))
    return result


def expand_ids(cats: Dict[str, dict], cat_ids: Iterable[str]) -> List[str]:
    """把分类 ID 集合展开为「自身 + 全部子孙」

    未知 ID 原样保留：调用方可能传入已被删除的分类，
    交给下游按「无对应集合」处理，比在这里静默丢弃更容易排查。
    """
    expanded: Set[str] = set()
    for cat_id in cat_ids or []:
        if not cat_id:
            continue
        expanded.add(cat_id)
        if cat_id in cats:
            expanded.update(descendant_ids(cats, cat_id))
    return sorted(expanded)


class CategoryTree:
    """分类树只读视图"""

    def __init__(self, meta_file: str = None):
        self.meta_file = meta_file or os.path.join(
            settings.documents_dir, "_metadata.json"
        )

    def _load(self) -> dict:
        try:
            with open(self.meta_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError, OSError):
            return {}

    def categories(self) -> Dict[str, dict]:
        return self._load().get("categories", {}) or {}

    def expand(self, cat_ids: Optional[Iterable[str]]) -> Optional[List[str]]:
        """展开分类 ID；传入 None 或空表示不限定范围，原样返回 None"""
        if not cat_ids:
            return None
        return expand_ids(self.categories(), cat_ids)

    def path_of(self, cats: Dict[str, dict], cat_id: str) -> str:
        """面包屑路径，如「产品文档 / 智能扫地机器人」"""
        names: List[str] = []
        cursor = cat_id
        seen: Set[str] = set()
        while cursor and cursor in cats and cursor not in seen:
            seen.add(cursor)
            names.insert(0, (cats[cursor] or {}).get("name", cursor))
            cursor = (cats[cursor] or {}).get("parent_id")
        return " / ".join(names)

    def summarize(self, allowed_ids: Optional[Iterable[str]] = None) -> List[dict]:
        """输出供 Router 决策的分类摘要

        只列出「自身或子孙下挂有文档」的分类，避免把空分支塞进 prompt
        浪费 token、干扰判断。allowed_ids 用于按角色权限裁剪可见范围。
        """
        meta = self._load()
        cats = meta.get("categories", {}) or {}
        if not cats:
            return []

        direct_count: Dict[str, int] = {}
        for doc in (meta.get("documents", {}) or {}).values():
            cid = (doc or {}).get("category_id") or DEFAULT_CATEGORY_ID
            direct_count[cid] = direct_count.get(cid, 0) + 1

        allowed = set(allowed_ids) if allowed_ids is not None else None

        summary: List[dict] = []
        for cat_id, cat in cats.items():
            if allowed is not None and cat_id not in allowed:
                continue
            subtree = [cat_id] + descendant_ids(cats, cat_id)
            total = sum(direct_count.get(cid, 0) for cid in subtree)
            if total == 0:
                continue
            summary.append({
                "id": cat_id,
                "name": (cat or {}).get("name", ""),
                "path": self.path_of(cats, cat_id),
                "description": (cat or {}).get("description", ""),
                "doc_count": total,
            })

        summary.sort(key=lambda item: item["path"])
        return summary
