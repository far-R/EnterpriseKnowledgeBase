"""日志查询 API 路由"""

from fastapi import APIRouter, Depends
from typing import Optional

from app.deps import get_current_user, PermissionChecker
from app.services.log_service import LogService

router = APIRouter()
require_view = PermissionChecker("log:view")


def get_log_service():
    return LogService()


@router.get("/operations")
async def list_operation_logs(
    page: int = 1,
    page_size: int = 20,
    action: Optional[str] = None,
    user_id: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    log_service: LogService = Depends(get_log_service),
    _=Depends(require_view),
):
    """操作日志列表"""
    return log_service.get_operations(
        page=page,
        page_size=page_size,
        action=action,
        user_id=user_id,
        start_date=start_date,
        end_date=end_date,
    )


@router.get("/queries")
async def list_query_logs(
    page: int = 1,
    page_size: int = 20,
    user_id: Optional[str] = None,
    log_service: LogService = Depends(get_log_service),
    _=Depends(require_view),
):
    """问答日志列表"""
    return log_service.get_queries(
        page=page,
        page_size=page_size,
        user_id=user_id,
    )


@router.get("/stats")
async def query_stats(
    log_service: LogService = Depends(get_log_service),
    _=Depends(require_view),
):
    """问答统计"""
    return log_service.get_stats()
