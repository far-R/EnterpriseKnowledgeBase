"""全局配置 - 通过 .env 文件 + 环境变量加载"""

from pathlib import Path
from pydantic_settings import BaseSettings
from pydantic import model_validator

# 基准目录：config.py 的父目录的父目录（即 backend/）
BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    # DeepSeek API
    deepseek_api_key: str = ""
    # deepseek-chat / deepseek-reasoner 两个旧别名已于 2026-07-24 下线
    deepseek_model: str = "deepseek-v4-flash"
    # 知识库自动路由用的小模型
    router_model: str = "deepseek-v4-flash"

    # Embedding 模型
    embedding_model_name: str = "BAAI/bge-base-zh-v1.5"
    embedding_model_path: str = "/data/fyf/models/bge-base-zh-v1.5"

    # Chroma 持久化
    chroma_persist_dir: str = "data/chroma_db"

    # 文档存储
    documents_dir: str = "data/documents"

    # 用户数据
    users_file: str = "data/users.json"

    # 切片参数
    chunk_size: int = 512
    chunk_overlap: int = 102  # 20% of 512

    # 检索参数
    top_k: int = 5

    # JWT 认证
    jwt_secret: str = "default-secret-change-me"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 480

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}

    @model_validator(mode="after")
    def resolve_paths(self):
        """将所有相对路径解析为基于 BASE_DIR 的绝对路径"""
        for field in ["embedding_model_path", "chroma_persist_dir", "documents_dir", "users_file"]:
            val = getattr(self, field)
            if val and not Path(val).is_absolute():
                setattr(self, field, str(BASE_DIR / val))
        return self


settings = Settings()


# 确保数据目录存在
def ensure_dirs():
    for d in [
        settings.documents_dir,
        settings.chroma_persist_dir,
        str(BASE_DIR / "data/logs"),
        Path(settings.embedding_model_path).parent,
    ]:
        Path(d).mkdir(parents=True, exist_ok=True)
