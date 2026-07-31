"""检索 API 路由"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException

from app.deps import get_current_user, PermissionChecker
from app.core.llama_index_setup import get_embed_model
from app.core.retriever import HybridRetriever
from app.config import settings
from app.utils.category_tree import CategoryTree
from app.utils.json_db import JsonDatabase

router = APIRouter()
require_view = PermissionChecker("document:view")


def get_retriever():
    import chromadb
    embed_model = get_embed_model()
    chroma_client = chromadb.PersistentClient(path=settings.chroma_persist_dir)
    return HybridRetriever(embed_model, chroma_client)


def resolve_scope(category_id: Optional[str], role: str) -> Optional[list]:
    """把选中分类展开为「自身 + 子孙」，再收敛到角色授权范围

    检索按分类节点隔离，不展开的话选中非叶子分类会命中不到任何集合。
    """
    tree = CategoryTree()
    requested = tree.expand([category_id] if category_id else None)

    configured = JsonDatabase(settings.users_file).get_accessible_knowledge_bases(role) or []
    if "*" in configured:
        return requested

    allowed = tree.expand(configured) or []
    if requested is None:
        return allowed
    allowed_set = set(allowed)
    return [cid for cid in requested if cid in allowed_set]


@router.get("")
async def search(
    q: str,
    mode: str = "hybrid",
    category_id: Optional[str] = None,
    file_type: Optional[str] = None,
    page: int = 1,
    page_size: int = 20,
    user: dict = Depends(get_current_user),
    _=Depends(require_view),
):
    """混合检索"""
    category_ids = resolve_scope(category_id, user.get("role", ""))
    retriever = get_retriever()

    # 从配置文件读取 alpha 参数
    from app.services.settings_service import SettingsService
    settings_service = SettingsService()
    alpha = settings_service.get_setting("retrieval", "alpha", 0.6)

    if mode == "semantic":
        results = retriever.semantic_search(q, top_k=page_size, category_ids=category_ids)
    elif mode == "keyword":
        results = retriever.keyword_search(q, top_k=page_size, category_ids=category_ids)
    else:
        results = retriever.hybrid_search(q, top_k=page_size, alpha=alpha, category_ids=category_ids)

    items = [r.to_dict() for r in results]
    return {
        "items": items,
        "total": len(items),
        "page": page,
        "page_size": page_size,
    }


@router.get("/semantic")
async def semantic_search(
    q: str,
    top_k: int = 10,
    category_id: Optional[str] = None,
    user: dict = Depends(get_current_user),
    _=Depends(require_view),
):
    """纯语义检索"""
    category_ids = resolve_scope(category_id, user.get("role", ""))
    retriever = get_retriever()
    results = retriever.semantic_search(q, top_k=top_k, category_ids=category_ids)
    return {"items": [r.to_dict() for r in results]}


@router.get("/keyword")
async def keyword_search(
    q: str,
    top_k: int = 10,
    category_id: Optional[str] = None,
    user: dict = Depends(get_current_user),
    _=Depends(require_view),
):
    """纯关键词检索"""
    category_ids = resolve_scope(category_id, user.get("role", ""))
    retriever = get_retriever()
    results = retriever.keyword_search(q, top_k=top_k, category_ids=category_ids)
    return {"items": [r.to_dict() for r in results]}
