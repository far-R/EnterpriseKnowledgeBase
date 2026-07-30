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
    include_children: bool = False,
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
        include_children=include_children,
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
    user: dict = Depends(get_current_user),
    doc_service: DocumentService = Depends(get_doc_service),
    log_service: LogService = Depends(get_log_service),
    _=Depends(require_edit),
):
    """新建分类目录"""
    try:
        result = doc_service.create_category(body.name, body.parent_id, body.description)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    log_service.log_operation(
        user_id=user["id"],
        username=user.get("display_name", ""),
        action="category:create",
        target=body.name,
        detail=f"新建分类 {body.name}" + (f"（父分类 {body.parent_id}）" if body.parent_id else ""),
    )
    return result


class MoveDocumentsRequest(BaseModel):
    doc_ids: list[str]
    category_id: str


@router.post("/categories/move-documents")
async def move_documents(
    body: MoveDocumentsRequest,
    user: dict = Depends(get_current_user),
    doc_service: DocumentService = Depends(get_doc_service),
    log_service: LogService = Depends(get_log_service),
    _=Depends(require_edit),
):
    """批量把文档移动到指定分类（同步迁移向量）"""
    try:
        result = doc_service.move_documents(body.doc_ids, body.category_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    log_service.log_operation(
        user_id=user["id"],
        username=user.get("display_name", ""),
        action="category:move_documents",
        target=body.category_id,
        detail=f"移动 {result['moved_count']} 个文档到分类 {body.category_id}",
    )
    return result


@router.get("/categories/{cat_id}")
async def get_category(
    cat_id: str,
    doc_service: DocumentService = Depends(get_doc_service),
    _=Depends(require_view),
):
    """分类详情（含子分类与路径）"""
    cat = doc_service.get_category(cat_id)
    if not cat:
        raise HTTPException(status_code=404, detail="分类不存在")
    return cat


class UpdateCategoryRequest(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    parent_id: Optional[str] = None
    # 单独用一个开关区分"不改父级"和"移到顶层"，因为两者的 parent_id 都是 None
    change_parent: bool = False


@router.put("/categories/{cat_id}")
async def update_category(
    cat_id: str,
    body: UpdateCategoryRequest,
    user: dict = Depends(get_current_user),
    doc_service: DocumentService = Depends(get_doc_service),
    log_service: LogService = Depends(get_log_service),
    _=Depends(require_edit),
):
    """更新分类"""
    try:
        cat = doc_service.update_category(
            cat_id,
            name=body.name,
            description=body.description,
            parent_id=body.parent_id,
            change_parent=body.change_parent,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    if not cat:
        raise HTTPException(status_code=404, detail="分类不存在")
    log_service.log_operation(
        user_id=user["id"],
        username=user.get("display_name", ""),
        action="category:update",
        target=cat.get("name", cat_id),
        detail=f"更新分类 {cat.get('name', cat_id)}",
    )
    return cat


@router.delete("/categories/{cat_id}")
async def delete_category(
    cat_id: str,
    move_to: Optional[str] = None,
    user: dict = Depends(get_current_user),
    doc_service: DocumentService = Depends(get_doc_service),
    log_service: LogService = Depends(get_log_service),
    _=Depends(require_delete),
):
    """删除分类（含子分类），其下文档迁移到 move_to，默认迁到默认分类"""
    cat = doc_service.get_category(cat_id)
    if not cat:
        raise HTTPException(status_code=404, detail="分类不存在")
    try:
        result = doc_service.delete_category(cat_id, move_to)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    log_service.log_operation(
        user_id=user["id"],
        username=user.get("display_name", ""),
        action="category:delete",
        target=cat.get("name", cat_id),
        detail=(
            f"删除分类 {cat.get('name', cat_id)}（含 {result['deleted_categories']} 个分类），"
            f"迁移 {result['moved_documents']} 个文档"
        ),
    )
    return {"message": "分类已删除", **result}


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


class UpdateDocumentRequest(BaseModel):
    category_id: Optional[str] = None
    tags: Optional[str] = None
    weight: Optional[float] = None


@router.put("/{doc_id}")
async def update_document(
    doc_id: str,
    body: UpdateDocumentRequest,
    user: dict = Depends(get_current_user),
    doc_service: DocumentService = Depends(get_doc_service),
    log_service: LogService = Depends(get_log_service),
    _=Depends(require_edit),
):
    """更新文档信息"""
    updates = {}
    if body.category_id is not None:
        updates["category_id"] = body.category_id
    if body.tags is not None:
        updates["tags"] = [t.strip() for t in body.tags.split(",") if t.strip()]
    if body.weight is not None:
        updates["weight"] = body.weight

    try:
        doc = doc_service.update_document(doc_id, updates)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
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
