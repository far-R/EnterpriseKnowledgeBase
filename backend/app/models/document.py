"""文档相关 Pydantic 模型"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class CategoryCreate(BaseModel):
    """新建分类目录"""
    name: str
    parent_id: Optional[str] = None
    description: Optional[str] = ""


class CategoryOut(BaseModel):
    """分类目录输出"""
    id: str
    name: str
    parent_id: Optional[str] = None
    description: str = ""
    children: list = []


class DocumentUploadResponse(BaseModel):
    """上传响应"""
    id: str
    filename: str
    status: str  # success / processing / error
    message: str = ""


class DocumentUpdate(BaseModel):
    """更新文档信息"""
    category_id: Optional[str] = None
    tags: Optional[list[str]] = None
    weight: Optional[float] = None


class DocumentOut(BaseModel):
    """文档输出"""
    id: str
    filename: str
    original_name: str
    file_type: str
    file_size: int
    category_id: str = ""
    category_name: str = ""
    tags: list[str] = []
    weight: float = 1.0
    version: int = 1
    is_archived: bool = False
    uploader: str = ""
    uploader_name: str = ""
    created_at: str = ""
    updated_at: str = ""
    chunk_count: int = 0


class DocumentVersionOut(BaseModel):
    """文档版本输出"""
    version: int
    filename: str
    file_size: int
    uploader: str
    created_at: str
    change_note: str = ""


class DocumentListResponse(BaseModel):
    """文档列表（分页）"""
    items: list[DocumentOut]
    total: int
    page: int
    page_size: int
