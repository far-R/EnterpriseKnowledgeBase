"""索引管理 API 路由"""

from fastapi import APIRouter, Depends

from app.deps import PermissionChecker
from app.services.index_service import IndexService

router = APIRouter()
require_rebuild = PermissionChecker("index:rebuild")
require_clean = PermissionChecker("index:clean")
require_view = PermissionChecker("index:view")


def get_index_service():
    return IndexService()


@router.post("/build")
async def rebuild_index(
    category: str = "default",
    index_service: IndexService = Depends(get_index_service),
    _=Depends(require_rebuild),
):
    """构建/重建索引"""
    return index_service.rebuild(category)


@router.post("/clean")
async def clean_index(
    index_service: IndexService = Depends(get_index_service),
    _=Depends(require_clean),
):
    """清理索引中失效数据"""
    return index_service.clean()


@router.get("/status")
async def index_status(
    index_service: IndexService = Depends(get_index_service),
    _=Depends(require_view),
):
    """索引状态查询"""
    return index_service.get_status()
