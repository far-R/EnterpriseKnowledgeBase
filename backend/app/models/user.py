"""用户/角色相关 Pydantic 模型"""

from typing import Optional
from pydantic import BaseModel


class LoginRequest(BaseModel):
    """登录请求"""
    username: str
    password: str


class LoginResponse(BaseModel):
    """登录响应"""
    access_token: str
    token_type: str = "bearer"
    user: "UserInfo"


class UserInfo(BaseModel):
    """用户信息"""
    id: str
    username: str
    display_name: str
    role: str
    status: str


class UserCreate(BaseModel):
    """创建用户请求"""
    username: str
    password: str
    display_name: str = ""
    role: str = "employee"


class UserUpdate(BaseModel):
    """更新用户请求"""
    display_name: Optional[str] = None
    password: Optional[str] = None
    role: Optional[str] = None


class UserStatusUpdate(BaseModel):
    """启用/禁用用户"""
    status: str  # active / disabled


class UserOut(BaseModel):
    """用户输出"""
    id: str
    username: str
    display_name: str
    role: str
    status: str
    created_at: str


class RoleOut(BaseModel):
    """角色输出"""
    id: str
    name: str
    description: str
    permissions: list[str]


class RoleUpdate(BaseModel):
    """更新角色权限"""
    permissions: list[str]
    description: Optional[str] = None
