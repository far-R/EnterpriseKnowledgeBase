"""系统设置服务"""

import os
import json
from typing import Optional
from pathlib import Path

from app.config import settings


class SettingsService:
    """系统设置服务"""

    def __init__(self):
        self.settings_file = os.path.join(settings.documents_dir, "..", "system_settings.json")
        self.settings_file = str(Path(self.settings_file).resolve())
        self._ensure_settings()

    def _ensure_settings(self):
        """确保配置文件存在，初始化默认值"""
        if not os.path.exists(self.settings_file):
            default_settings = self._get_default_settings()
            self._save_settings(default_settings)

    def _get_default_settings(self) -> dict:
        """获取默认配置"""
        return {
            # 只读参数（展示用）
            "readonly": {
                "embedding_model_name": settings.embedding_model_name,
                "embedding_model_path": settings.embedding_model_path,
                "chroma_persist_dir": settings.chroma_persist_dir,
                "documents_dir": settings.documents_dir,
            },
            # 切片参数（需重建索引）
            "chunking": {
                "chunk_size": settings.chunk_size,
                "chunk_overlap": settings.chunk_overlap,
            },
            # 检索参数（实时生效）
            "retrieval": {
                "top_k": settings.top_k,
                "alpha": 0.6,
                "retrieval_top_k": 5,
            },
            # 问答参数（实时生效）
            "qa": {
                "deepseek_model": settings.deepseek_model,
                "router_model": settings.router_model,
                "max_history_turns": 10,
                "summarize_max_chars": 8000,
            },
        }

    def _load_settings(self) -> dict:
        """加载配置"""
        try:
            with open(self.settings_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return self._get_default_settings()

    def _save_settings(self, data: dict):
        """保存配置"""
        with open(self.settings_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def get_settings(self) -> dict:
        """获取当前配置"""
        return self._load_settings()

    def update_settings(self, updates: dict) -> dict:
        """更新配置"""
        current = self._load_settings()

        # 更新切片参数
        if "chunking" in updates:
            current["chunking"].update(updates["chunking"])

        # 更新检索参数
        if "retrieval" in updates:
            current["retrieval"].update(updates["retrieval"])

        # 更新问答参数
        if "qa" in updates:
            current["qa"].update(updates["qa"])

        self._save_settings(current)
        return current

    def get_setting(self, category: str, key: str, default=None):
        """获取单个配置项"""
        settings_data = self._load_settings()
        return settings_data.get(category, {}).get(key, default)
