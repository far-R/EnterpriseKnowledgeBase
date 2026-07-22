"""用户管理 API 路由"""

from fastapi import APIRouter, Depends, HTTPException

from app.deps import get_current_user, get_json_db, get_auth_service, PermissionChecker
from app.models.user import (
    UserCreate, UserUpdate, UserStatusUpdate, UserOut,
    RoleOut, RoleUpdate,
)
from app.services.user_service import UserService

router = APIRouter()
require_admin = PermissionChecker("user:edit")
require_view = PermissionChecker("user:view")


def get_user_service(json_db=Depends(get_json_db), auth_service=Depends(get_auth_service)):
    return UserService(json_db, auth_service)


@router.get("", response_model=list[UserOut])
async def list_users(
    user_service: UserService = Depends(get_user_service),
    _=Depends(require_view),
):
    """获取用户列表"""
    return user_service.get_users()


@router.post("", response_model=UserOut)
async def create_user(
    req: UserCreate,
    user_service: UserService = Depends(get_user_service),
    _=Depends(require_admin),
):
    """新增用户"""
    try:
        return user_service.create_user(
            username=req.username,
            password=req.password,
            display_name=req.display_name,
            role=req.role,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/{user_id}", response_model=UserOut)
async def update_user(
    user_id: str,
    req: UserUpdate,
    user_service: UserService = Depends(get_user_service),
    _=Depends(require_admin),
):
    """编辑用户"""
    user = user_service.update_user(user_id, req.model_dump(exclude_none=True))
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    return user


@router.delete("/{user_id}")
async def delete_user(
    user_id: str,
    user_service: UserService = Depends(get_user_service),
    current_user: dict = Depends(get_current_user),
):
    """删除用户（仅 super_admin）"""
    if current_user.get("role") != "super_admin":
        raise HTTPException(status_code=403, detail="仅超级管理员可删除用户")
    if current_user["id"] == user_id:
        raise HTTPException(status_code=400, detail="不能删除自己")
    if not user_service.delete_user(user_id):
        raise HTTPException(status_code=404, detail="用户不存在")
    return {"message": "用户已删除"}


@router.put("/{user_id}/status", response_model=UserOut)
async def set_user_status(
    user_id: str,
    req: UserStatusUpdate,
    user_service: UserService = Depends(get_user_service),
    _=Depends(require_admin),
):
    """启用/禁用用户"""
    user = user_service.set_status(user_id, req.status)
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    return user


@router.get("/roles", response_model=list[RoleOut])
async def list_roles(
    user_service: UserService = Depends(get_user_service),
    _=Depends(require_view),
):
    """获取角色列表"""
    return user_service.get_roles()


@router.put("/roles/{role_id}", response_model=RoleOut)
async def update_role(
    role_id: str,
    req: RoleUpdate,
    user_service: UserService = Depends(get_user_service),
    _=Depends(require_admin),
):
    """编辑角色权限"""
    role = user_service.update_role(role_id, req.permissions, req.description)
    if not role:
        raise HTTPException(status_code=404, detail="角色不存在")
    return role
