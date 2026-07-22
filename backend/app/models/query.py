"""问答相关 Pydantic 模型"""

from typing import Optional
from pydantic import BaseModel


class SourceInfo(BaseModel):
    """溯源信息"""
    document_id: str
    document_name: str
    chunk_index: int
    chunk_text: str
    score: float
    upload_time: str
    category: str = ""


class AskRequest(BaseModel):
    """单轮问答请求"""
    question: str
    category_ids: Optional[list[str]] = None  # 限定知识库范围


class ChatRequest(BaseModel):
    """多轮对话请求"""
    question: str
    session_id: Optional[str] = None
    history: Optional[list[dict]] = None  # [{"role": "user"/"assistant", "content": "..."}]
    category_ids: Optional[list[str]] = None


class AskResponse(BaseModel):
    """问答响应"""
    answer: str
    sources: list[SourceInfo] = []
    similar_questions: list[str] = []
    session_id: str = ""


class SummarizeRequest(BaseModel):
    """文档总结请求"""
    document_ids: list[str]


class QueryHistoryOut(BaseModel):
    """问答历史记录"""
    id: str
    question: str
    answer: str
    sources: list[SourceInfo] = []
    user_id: str
    username: str
    created_at: str
    time_cost: float


class SearchRequest(BaseModel):
    """检索请求"""
    query: str
    mode: str = "hybrid"  # hybrid / semantic / keyword
    category_ids: Optional[list[str]] = None
    file_types: Optional[list[str]] = None
    page: int = 1
    page_size: int = 20


class SearchResultItem(BaseModel):
    """检索结果项"""
    document_id: str
    document_name: str
    chunk_text: str
    score: float
    file_type: str = ""
    upload_time: str = ""
    category: str = ""


class SearchResponse(BaseModel):
    """检索响应"""
    items: list[SearchResultItem]
    total: int
    page: int
    page_size: int
