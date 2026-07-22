"""认证服务 - JWT 登录 + bcrypt 密码"""

from datetime import datetime, timedelta, timezone
from typing import Optional

from jose import JWTError, jwt
import bcrypt

from app.utils.json_db import JsonDatabase


class AuthService:
    """认证服务"""

    def __init__(self, jwt_secret: str, users_db: JsonDatabase):
        self.jwt_secret = jwt_secret
        self.users_db = users_db

    def hash_password(self, password: str) -> str:
        """密码哈希"""
        return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """密码校验"""
        return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))

    def authenticate(self, username: str, password: str) -> Optional[str]:
        """认证用户，成功返回 JWT Token"""
        user = self.users_db.get_user(username)
        if not user:
            return None
        if user.get("status") != "active":
            return None
        if not self.verify_password(password, user["password_hash"]):
            return None
        return self._create_token(user)

    def _create_token(self, user: dict) -> str:
        """生成 JWT Token"""
        now = datetime.now(timezone.utc)
        expire = now + timedelta(minutes=480)
        payload = {
            "sub": user["id"],
            "username": user["username"],
            "role": user["role"],
            "iat": now,
            "exp": expire,
        }
        return jwt.encode(payload, self.jwt_secret, algorithm="HS256")

    def verify_token(self, token: str) -> Optional[dict]:
        """验证 Token，返回 payload"""
        try:
            payload = jwt.decode(token, self.jwt_secret, algorithms=["HS256"])
            return payload
        except JWTError:
            return None
