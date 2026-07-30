"""系统设置 API 路由"""

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Optional

from app.deps import PermissionChecker
from app.services.settings_service import SettingsService

router = APIRouter()
require_view = PermissionChecker("settings:view")
require_edit = PermissionChecker("settings:edit")


def get_settings_service():
    return SettingsService()


class ChunkingSettings(BaseModel):
    chunk_size: Optional[int] = None
    chunk_overlap: Optional[int] = None


class RetrievalSettings(BaseModel):
    top_k: Optional[int] = None
    alpha: Optional[float] = None
    retrieval_top_k: Optional[int] = None


class QASettings(BaseModel):
    deepseek_model: Optional[str] = None
    max_history_turns: Optional[int] = None
    summarize_max_chars: Optional[int] = None


class SettingsUpdateRequest(BaseModel):
    chunking: Optional[ChunkingSettings] = None
    retrieval: Optional[RetrievalSettings] = None
    qa: Optional[QASettings] = None


@router.get("")
async def get_settings(
    service: SettingsService = Depends(get_settings_service),
    _=Depends(require_view),
):
    """获取系统设置"""
    return service.get_settings()


@router.post("")
async def update_settings(
    request: SettingsUpdateRequest,
    service: SettingsService = Depends(get_settings_service),
    _=Depends(require_edit),
):
    """更新系统设置"""
    updates = {}
    if request.chunking:
        updates["chunking"] = request.chunking.model_dump(exclude_none=True)
    if request.retrieval:
        updates["retrieval"] = request.retrieval.model_dump(exclude_none=True)
    if request.qa:
        updates["qa"] = request.qa.model_dump(exclude_none=True)

    result = service.update_settings(updates)

    # 判断是否有需要重建索引的参数
    needs_rebuild = "chunking" in updates and len(updates["chunking"]) > 0

    return {
        "status": "success",
        "data": result,
        "needs_rebuild": needs_rebuild,
        "message": "设置已保存" + ("，切片参数已修改，请重建索引以应用到已有文档" if needs_rebuild else "，已立即生效"),
    }
