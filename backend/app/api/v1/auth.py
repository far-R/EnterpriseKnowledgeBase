"""认证 API 路由"""

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.security import HTTPBearer

from app.deps import get_current_user, get_auth_service
from app.models.user import LoginRequest, LoginResponse, UserInfo
from app.services.auth_service import AuthService

router = APIRouter()
security = HTTPBearer()


@router.post("/login", response_model=LoginResponse)
async def login(
    req: LoginRequest,
    auth_service: AuthService = Depends(get_auth_service),
    request: Request = None,
):
    """用户登录"""
    token = auth_service.authenticate(req.username, req.password)
    if not token:
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    user = auth_service.users_db.get_user(req.username)
    return LoginResponse(
        access_token=token,
        user=UserInfo(
            id=user["id"],
            username=user["username"],
            display_name=user.get("display_name", user["username"]),
            role=user["role"],
            status=user["status"],
        ),
    )


@router.post("/logout")
async def logout(user: dict = Depends(get_current_user)):
    """退出登录（前端清除 Token，后端记录日志）"""
    return {"message": "已退出登录"}


@router.get("/me", response_model=UserInfo)
async def get_me(user: dict = Depends(get_current_user)):
    """获取当前用户信息"""
    return UserInfo(
        id=user["id"],
        username=user["username"],
        display_name=user.get("display_name", user["username"]),
        role=user["role"],
        status=user["status"],
    )
