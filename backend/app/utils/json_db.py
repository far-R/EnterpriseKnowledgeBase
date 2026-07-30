"""简易 JSON 文件数据库 - 用户/角色/权限数据存储"""

import json
import os
from typing import Optional


class JsonDatabase:
    """基于 JSON 文件的简易数据库，用于存储用户和角色数据"""

    def __init__(self, file_path: str):
        self.file_path = file_path
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        if not os.path.exists(file_path):
            self._write_default()

    def _write_default(self):
        """写入默认数据（超级管理员账号 + 预设角色）"""
        default_data = {
            "users": [
                {
                    "id": "u_admin",
                    "username": "admin",
                    "password_hash": "",
                    "display_name": "超级管理员",
                    "role": "super_admin",
                    "status": "active",
                    "created_at": "2025-07-01T00:00:00",
                    "updated_at": "2025-07-01T00:00:00",
                }
            ],
            "roles": {
                "super_admin": {
                    "name": "超级管理员",
                    "description": "拥有全部权限",
                    "permissions": ["*"],
                },
                "admin": {
                    "name": "运维管理员",
                    "description": "系统运维管理",
                    "permissions": [
                        "document:upload", "document:delete", "document:edit",
                        "document:view",
                        "index:rebuild", "index:clean", "index:view",
                        "user:view", "user:edit",
                        "log:view",
                        "query:ask", "query:history", "query:all",
                        "settings:view", "settings:edit",
                    ],
                },
                "employee": {
                    "name": "普通员工",
                    "description": "普通知识查阅员",
                    "permissions": [
                        "document:view",
                        "query:ask", "query:history",
                    ],
                },
                "guest": {
                    "name": "访客",
                    "description": "仅可查看公开文档",
                    "permissions": ["document:view_published"],
                },
            },
            "role_knowledge_base_access": {
                "super_admin": ["*"],
                "admin": ["*"],
                "employee": ["default"],
                "guest": [],
            },
        }
        self.write(default_data)

    def read(self) -> dict:
        """读取全部数据"""
        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            self._write_default()
            return self.read()

    def write(self, data: dict):
        """写入全部数据"""
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def get_user(self, username: str) -> Optional[dict]:
        """通过用户名查找用户"""
        data = self.read()
        for u in data.get("users", []):
            if u["username"] == username:
                return u
        return None

    def get_user_by_id(self, user_id: str) -> Optional[dict]:
        """通过用户ID查找用户"""
        data = self.read()
        for u in data.get("users", []):
            if u["id"] == user_id:
                return u
        return None

    def get_role_permissions(self, role: str) -> list:
        """获取角色权限列表"""
        data = self.read()
        role_info = data.get("roles", {}).get(role, {})
        return role_info.get("permissions", [])

    def check_permission(self, role: str, permission: str) -> bool:
        """检查角色是否有指定权限"""
        permissions = self.get_role_permissions(role)
        return "*" in permissions or permission in permissions

    def get_accessible_knowledge_bases(self, role: str) -> list:
        """获取角色可访问的知识库列表"""
        data = self.read()
        return data.get("role_knowledge_base_access", {}).get(role, [])
