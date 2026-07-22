"""FastAPI 依赖注入 - 认证 & 权限校验"""

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from app.config import settings
from app.utils.json_db import JsonDatabase
from app.services.auth_service import AuthService

security = HTTPBearer()
json_db = JsonDatabase(settings.users_file)
auth_service = AuthService(settings.jwt_secret, json_db)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
):
    """校验 JWT Token，返回当前用户信息"""
    token = credentials.credentials
    payload = auth_service.verify_token(token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的认证凭证",
        )
    user = json_db.get_user_by_id(payload.get("sub"))
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户不存在",
        )
    if user.get("status") != "active":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="账号已被禁用",
        )
    return user


class PermissionChecker:
    """权限校验依赖 - 检查当前用户是否拥有指定权限"""

    def __init__(self, permission: str):
        self.permission = permission

    async def __call__(self, user: dict = Depends(get_current_user)):
        role = user.get("role", "guest")
        permissions = json_db.get_role_permissions(role)
        if "*" not in permissions and self.permission not in permissions:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"无权限执行此操作 (需要: {self.permission})",
            )
        return user


def get_json_db() -> JsonDatabase:
    return json_db


def get_auth_service() -> AuthService:
    return auth_service
