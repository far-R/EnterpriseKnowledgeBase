"""文档管理 API 路由"""

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Request
from typing import Optional
from pydantic import BaseModel

from app.deps import get_current_user, PermissionChecker
from app.services.document_service import DocumentService
from app.services.log_service import LogService

router = APIRouter()
require_upload = PermissionChecker("document:upload")
require_view = PermissionChecker("document:view")
require_delete = PermissionChecker("document:delete")
require_edit = PermissionChecker("document:edit")


def get_doc_service():
    return DocumentService()


def get_log_service():
    return LogService()


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    category_id: str = Form("default"),
    tags: str = Form(""),
    user: dict = Depends(get_current_user),
    doc_service: DocumentService = Depends(get_doc_service),
    log_service: LogService = Depends(get_log_service),
    _=Depends(require_upload),
):
    """单文件上传"""
    try:
        tag_list = [t.strip() for t in tags.split(",") if t.strip()] if tags else []
        result = doc_service.upload_document(
            file_obj=file,
            uploader=user.get("id", ""),
            category_id=category_id,
            tags=tag_list,
        )
        log_service.log_operation(
            user_id=user["id"],
            username=user.get("display_name", ""),
            action="document:upload",
            target=file.filename,
            detail=f"上传文档 {file.filename}，共 {result.get('chunk_count', 0)} 个切片",
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("")
async def list_documents(
    page: int = 1,
    page_size: int = 20,
    category_id: Optional[str] = None,
    file_type: Optional[str] = None,
    is_archived: Optional[bool] = None,
    keyword: Optional[str] = None,
    doc_service: DocumentService = Depends(get_doc_service),
    _=Depends(require_view),
):
    """文档列表（分页+筛选）"""
    return doc_service.get_documents(
        page=page,
        page_size=page_size,
        category_id=category_id,
        file_type=file_type,
        is_archived=is_archived,
        keyword=keyword,
    )


# ===== 分类目录 =====

@router.get("/categories")
async def list_categories(
    doc_service: DocumentService = Depends(get_doc_service),
    _=Depends(require_view),
):
    """分类目录列表"""
    return doc_service.get_categories()


class CreateCategoryRequest(BaseModel):
    name: str
    parent_id: Optional[str] = None
    description: str = ""


@router.post("/categories")
async def create_category(
    body: CreateCategoryRequest,
    doc_service: DocumentService = Depends(get_doc_service),
    _=Depends(require_edit),
):
    """新建分类目录"""
    return doc_service.create_category(body.name, body.parent_id, body.description)


@router.get("/{doc_id}")
async def get_document(
    doc_id: str,
    doc_service: DocumentService = Depends(get_doc_service),
    _=Depends(require_view),
):
    """文档详情"""
    doc = doc_service.get_document(doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")
    return doc


@router.put("/{doc_id}")
async def update_document(
    doc_id: str,
    category_id: Optional[str] = None,
    tags: Optional[str] = None,
    weight: Optional[float] = None,
    user: dict = Depends(get_current_user),
    doc_service: DocumentService = Depends(get_doc_service),
    log_service: LogService = Depends(get_log_service),
    _=Depends(require_edit),
):
    """更新文档信息"""
    updates = {}
    if category_id is not None:
        updates["category_id"] = category_id
    if tags is not None:
        updates["tags"] = [t.strip() for t in tags.split(",") if t.strip()]
    if weight is not None:
        updates["weight"] = weight

    doc = doc_service.update_document(doc_id, updates)
    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")

    log_service.log_operation(
        user_id=user["id"],
        username=user.get("display_name", ""),
        action="document:update",
        target=doc.get("original_name", ""),
        detail=f"更新文档信息: {updates}",
    )
    return doc


@router.delete("/{doc_id}")
async def delete_document(
    doc_id: str,
    user: dict = Depends(get_current_user),
    doc_service: DocumentService = Depends(get_doc_service),
    log_service: LogService = Depends(get_log_service),
    _=Depends(require_delete),
):
    """删除文档"""
    doc = doc_service.get_document(doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")
    doc_service.delete_document(doc_id)
    log_service.log_operation(
        user_id=user["id"],
        username=user.get("display_name", ""),
        action="document:delete",
        target=doc.get("original_name", ""),
        detail=f"删除文档 {doc.get('original_name', '')}",
    )
    return {"message": "文档已删除"}


@router.post("/batch-delete")
async def batch_delete_documents(
    doc_ids: list[str],
    user: dict = Depends(get_current_user),
    doc_service: DocumentService = Depends(get_doc_service),
    log_service: LogService = Depends(get_log_service),
    _=Depends(require_delete),
):
    """批量删除文档"""
    deleted = []
    for doc_id in doc_ids:
        doc = doc_service.get_document(doc_id)
        if doc:
            doc_service.delete_document(doc_id)
            deleted.append(doc.get("original_name", ""))
    log_service.log_operation(
        user_id=user["id"],
        username=user.get("display_name", ""),
        action="document:batch_delete",
        target=f"{len(deleted)}个文档",
        detail=f"批量删除: {', '.join(deleted)}",
    )
    return {"message": f"已删除 {len(deleted)} 个文档", "count": len(deleted)}


@router.get("/{doc_id}/versions")
async def get_document_versions(
    doc_id: str,
    doc_service: DocumentService = Depends(get_doc_service),
    _=Depends(require_view),
):
    """历史版本列表"""
    return doc_service.get_versions(doc_id)


@router.put("/{doc_id}/archive")
async def archive_document(
    doc_id: str,
    user: dict = Depends(get_current_user),
    doc_service: DocumentService = Depends(get_doc_service),
    log_service: LogService = Depends(get_log_service),
    _=Depends(require_edit),
):
    """归档文档"""
    doc = doc_service.set_archive(doc_id, archived=True)
    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")
    log_service.log_operation(
        user_id=user["id"],
        username=user.get("display_name", ""),
        action="document:archive",
        target=doc.get("original_name", ""),
        detail="归档文档",
    )
    return {"message": "文档已归档"}


@router.put("/{doc_id}/restore")
async def restore_document(
    doc_id: str,
    user: dict = Depends(get_current_user),
    doc_service: DocumentService = Depends(get_doc_service),
    log_service: LogService = Depends(get_log_service),
    _=Depends(require_edit),
):
    """恢复归档"""
    doc = doc_service.set_archive(doc_id, archived=False)
    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")
    log_service.log_operation(
        user_id=user["id"],
        username=user.get("display_name", ""),
        action="document:restore",
        target=doc.get("original_name", ""),
        detail="恢复归档文档",
    )
    return {"message": "文档已恢复"}
