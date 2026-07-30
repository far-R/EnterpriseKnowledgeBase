"""索引管理服务"""

import os
import json
from app.config import settings
from app.core.llama_index_setup import get_embed_model
from app.core.index_manager import IndexManager


class IndexService:
    """索引管理服务"""

    def __init__(self):
        embed_model = get_embed_model()
        self.index_manager = IndexManager(embed_model)

    def get_status(self) -> dict:
        """获取索引状态"""
        return self.index_manager.get_index_status()

    def rebuild(self, category: str = "default") -> dict:
        """重建索引"""
        self.index_manager.rebuild_index(category)
        return {"status": "success", "message": f"分类 '{category}' 索引已重建"}

    def clean(self) -> dict:
        """清理孤立向量（检查元数据文件中是否还存在对应文档）"""
        # 读取有效的文档 ID 集合
        meta_file = os.path.join(settings.documents_dir, "_metadata.json")
        valid_doc_ids = set()
        if os.path.exists(meta_file):
            try:
                with open(meta_file, "r", encoding="utf-8") as f:
                    meta = json.load(f)
                    valid_doc_ids = set(meta.get("documents", {}).keys())
            except (json.JSONDecodeError, FileNotFoundError):
                pass

        count = self.index_manager.clean_orphan_vectors(valid_doc_ids)
        return {"status": "success", "message": f"已清理 {count} 个孤立向量"}
