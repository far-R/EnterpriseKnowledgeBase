"""用户管理服务 - 基于 JSON 文件的 CRUD"""

import uuid
from datetime import datetime
from typing import List, Optional

from app.utils.json_db import JsonDatabase
from app.services.auth_service import AuthService


class UserService:
    """用户管理服务"""

    def __init__(self, json_db: JsonDatabase, auth_service: AuthService):
        self.db = json_db
        self.auth_service = auth_service

    def get_users(self) -> List[dict]:
        """获取用户列表"""
        data = self.db.read()
        users = data.get("users", [])
        # 脱敏：不返回密码哈希
        return [
            {k: v for k, v in u.items() if k != "password_hash"}
            for u in users
        ]

    def get_user(self, user_id: str) -> Optional[dict]:
        """获取单个用户"""
        data = self.db.read()
        for u in data.get("users", []):
            if u["id"] == user_id:
                return {k: v for k, v in u.items() if k != "password_hash"}
        return None

    def create_user(self, username: str, password: str,
                    display_name: str = "", role: str = "employee") -> dict:
        """创建用户"""
        data = self.db.read()

        # 检查用户名重复
        for u in data.get("users", []):
            if u["username"] == username:
                raise ValueError(f"用户名 '{username}' 已存在")

        now = datetime.now().isoformat()
        new_user = {
            "id": f"u{uuid.uuid4().hex[:8]}",
            "username": username,
            "password_hash": self.auth_service.hash_password(password),
            "display_name": display_name or username,
            "role": role,
            "status": "active",
            "created_at": now,
            "updated_at": now,
        }
        data.setdefault("users", []).append(new_user)
        self.db.write(data)

        return {k: v for k, v in new_user.items() if k != "password_hash"}

    def update_user(self, user_id: str, updates: dict) -> Optional[dict]:
        """更新用户信息"""
        data = self.db.read()
        for u in data.get("users", []):
            if u["id"] == user_id:
                if "password" in updates and updates["password"]:
                    u["password_hash"] = self.auth_service.hash_password(updates["password"])
                if "display_name" in updates:
                    u["display_name"] = updates["display_name"]
                if "role" in updates:
                    u["role"] = updates["role"]
                u["updated_at"] = datetime.now().isoformat()
                self.db.write(data)
                return {k: v for k, v in u.items() if k != "password_hash"}
        return None

    def set_status(self, user_id: str, status: str) -> Optional[dict]:
        """启用/禁用用户"""
        data = self.db.read()
        for u in data.get("users", []):
            if u["id"] == user_id:
                u["status"] = status
                u["updated_at"] = datetime.now().isoformat()
                self.db.write(data)
                return {k: v for k, v in u.items() if k != "password_hash"}
        return None

    def delete_user(self, user_id: str) -> bool:
        """删除用户"""
        data = self.db.read()
        users = data.get("users", [])
        for i, u in enumerate(users):
            if u["id"] == user_id:
                users.pop(i)
                self.db.write(data)
                return True
        return False

    def get_roles(self) -> List[dict]:
        """获取角色列表"""
        data = self.db.read()
        roles = data.get("roles", {})
        return [
            {"id": k, "name": v.get("name", k), "description": v.get("description", ""),
             "permissions": v.get("permissions", [])}
            for k, v in roles.items()
        ]

    def update_role(self, role_id: str, permissions: List[str],
                    description: Optional[str] = None) -> Optional[dict]:
        """更新角色权限"""
        data = self.db.read()
        if role_id not in data.get("roles", {}):
            return None
        data["roles"][role_id]["permissions"] = permissions
        if description is not None:
            data["roles"][role_id]["description"] = description
        self.db.write(data)
        return {
            "id": role_id,
            "name": data["roles"][role_id].get("name", role_id),
            "description": data["roles"][role_id].get("description", ""),
            "permissions": permissions,
        }
