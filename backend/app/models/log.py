"""日志相关 Pydantic 模型"""

from typing import Optional
from pydantic import BaseModel


class OperationLogOut(BaseModel):
    """操作日志输出"""
    id: str
    user_id: str
    username: str
    action: str
    target: str
    detail: str
    ip_address: str
    created_at: str


class QueryLogOut(BaseModel):
    """问答日志输出"""
    id: str
    user_id: str
    username: str
    question: str
    answer: str
    source_docs: str
    time_cost: float
    created_at: str


class LogListResponse(BaseModel):
    """日志列表（分页）"""
    items: list
    total: int
    page: int
    page_size: int


class QueryStatsOut(BaseModel):
    """问答统计"""
    total_queries: int
    unique_users: int
    avg_time_cost: float
    top_questions: list[dict]  # [{"question": "...", "count": 10}]
