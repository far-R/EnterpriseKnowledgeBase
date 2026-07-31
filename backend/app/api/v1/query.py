"""智能问答 API 路由"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException

from app.deps import get_current_user, PermissionChecker
from app.models.query import AskRequest, ChatRequest, AskResponse, SummarizeRequest
from app.services.query_service import QueryService

router = APIRouter()
require_ask = PermissionChecker("query:ask")
require_history = PermissionChecker("query:history")


def get_query_service():
    return QueryService()


@router.post("/ask", response_model=AskResponse)
async def ask_question(
    req: AskRequest,
    user: dict = Depends(get_current_user),
    query_service: QueryService = Depends(get_query_service),
    _=Depends(require_ask),
):
    """单轮问答"""
    try:
        result = await query_service.ask(
            question=req.question,
            user_id=user.get("id", ""),
            category_ids=req.category_ids,
            kb_mode=req.kb_mode,
            role=user.get("role", ""),
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"问答处理失败: {str(e)}")


@router.post("/chat", response_model=AskResponse)
async def chat_conversation(
    req: ChatRequest,
    user: dict = Depends(get_current_user),
    query_service: QueryService = Depends(get_query_service),
    _=Depends(require_ask),
):
    """多轮对话"""
    try:
        result = await query_service.chat(
            question=req.question,
            history=req.history,
            user_id=user.get("id", ""),
            session_id=req.session_id or "",
            category_ids=req.category_ids,
            kb_mode=req.kb_mode,
            role=user.get("role", ""),
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"对话处理失败: {str(e)}")


@router.post("/summarize")
async def summarize_documents(
    req: SummarizeRequest,
    user: dict = Depends(get_current_user),
    query_service: QueryService = Depends(get_query_service),
    _=Depends(require_ask),
):
    """文档内容总结"""
    try:
        result = await query_service.summarize(
            document_ids=req.document_ids,
            category="default",
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"总结失败: {str(e)}")


@router.get("/history")
async def get_query_history(
    page: int = 1,
    page_size: int = 20,
    user: dict = Depends(get_current_user),
    query_service: QueryService = Depends(get_query_service),
    _=Depends(require_history),
):
    """问答历史记录"""
    return query_service.get_history(
        user_id=user.get("id", ""),
        page=page,
        page_size=page_size,
    )


@router.delete("/history/{log_id}")
async def delete_query_history(
    log_id: str,
    query_service: QueryService = Depends(get_query_service),
    _=Depends(require_history),
):
    """删除问答记录"""
    if not query_service.delete_history(log_id):
        raise HTTPException(status_code=404, detail="记录不存在")
    return {"message": "已删除"}
