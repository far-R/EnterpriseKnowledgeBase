"""v1 API 路由汇总"""

from fastapi import APIRouter

from app.api.v1 import auth as auth_route
from app.api.v1 import user as user_route
from app.api.v1 import document as document_route
from app.api.v1 import query as query_route
from app.api.v1 import search as search_route
from app.api.v1 import index as index_route
from app.api.v1 import log as log_route
from app.api.v1 import settings as settings_route

api_router = APIRouter()

api_router.include_router(auth_route.router, prefix="/auth", tags=["认证"])
api_router.include_router(user_route.router, prefix="/users", tags=["用户管理"])
api_router.include_router(document_route.router, prefix="/documents", tags=["文档管理"])
api_router.include_router(query_route.router, prefix="/query", tags=["智能问答"])
api_router.include_router(search_route.router, prefix="/search", tags=["检索"])
api_router.include_router(index_route.router, prefix="/index", tags=["索引管理"])
api_router.include_router(log_route.router, prefix="/logs", tags=["日志审计"])
api_router.include_router(settings_route.router, prefix="/settings", tags=["系统设置"])
