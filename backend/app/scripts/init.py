"""系统初始化脚本

创建必要的目录和初始数据。
使用方法: python -m app.scripts.init
"""

import os
import sys

# 将项目根目录加入 sys.path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, project_root)

from app.config import settings, ensure_dirs
from app.utils.json_db import JsonDatabase
from app.services.auth_service import AuthService


def init():
    """初始化系统"""
    print("=" * 50)
    print("企业私有知识库系统 - 初始化")
    print("=" * 50)

    # 1. 创建目录
    print("\n[1/3] 创建数据目录...")
    ensure_dirs()
    print("  ✓ data/documents/")
    print("  ✓ data/chroma_db/")
    print("  ✓ data/logs/")
    print("  ✓ models/bge-large-zh-v1.5/")

    # 2. 初始化用户数据（含默认超级管理员）
    print("\n[2/3] 初始化用户数据...")
    json_db = JsonDatabase(settings.users_file)
    auth_service = AuthService(settings.jwt_secret, json_db)

    # 设置默认管理员密码
    data = json_db.read()
    for user in data.get("users", []):
        if user["username"] == "admin":
            user["password_hash"] = auth_service.hash_password("admin123")
            print("  ✓ 超级管理员账号: admin / admin123")
            break
    json_db.write(data)
    print("  ✓ 预设角色: super_admin, admin, employee, guest")

    # 3. 检查 Embedding 模型
    print("\n[3/3] 检查 Embedding 模型...")
    model_path = settings.embedding_model_path
    if os.path.isdir(model_path) and os.listdir(model_path):
        print(f"  ✓ 本地模型已就绪: {model_path}")
    else:
        print(f"  ! 模型目录为空: {model_path}")
        print("  ! 首次运行将从 HuggingFace 自动下载（约 2GB）")
        print("  ! 或手动下载后放入该目录")
        print("    下载地址: https://modelscope.cn/models/BAAI/bge-large-zh-v1.5")

    print("\n" + "=" * 50)
    print("初始化完成！")
    print("启动服务: uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")
    print("=" * 50)


if __name__ == "__main__":
    init()
