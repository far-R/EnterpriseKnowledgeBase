"""BGE Embedding 模型封装 - 本地运行，支持本地路径加载"""

import os
from typing import List, Optional

from sentence_transformers import SentenceTransformer
from llama_index.core.base.embeddings.base import BaseEmbedding


class BGEEmbedding(BaseEmbedding):
    """BGE 中文 Embedding 模型封装
    
    优先从本地路径加载模型，路径不存在则从 HuggingFace 自动下载。
    """

    def __init__(
        self,
        model_name: str = "BAAI/bge-large-zh-v1.5",
        model_path: Optional[str] = None,
        device: str = "cpu",
        **kwargs,
    ):
        super().__init__(model_name=model_name, **kwargs)

        if model_path and os.path.isdir(model_path):
            print(f"[Embedding] 从本地路径加载模型: {model_path}")
            self._model = SentenceTransformer(model_path, device=device)
        else:
            print(f"[Embedding] 从 HuggingFace 下载模型: {model_name}")
            self._model = SentenceTransformer(model_name, device=device)

    def _get_text_embedding(self, text: str) -> List[float]:
        return self._model.encode(text, normalize_embeddings=True).tolist()

    def _get_text_embeddings(self, texts: List[str]) -> List[List[float]]:
        return self._model.encode(texts, normalize_embeddings=True).tolist()

    async def _aget_text_embedding(self, text: str) -> List[float]:
        return self._get_text_embedding(text)

    async def _aget_text_embeddings(self, texts: List[str]) -> List[List[float]]:
        return self._get_text_embeddings(texts)

    def _get_query_embedding(self, query: str) -> List[float]:
        """查询向量化 - 添加 BGE 要求的前缀指令"""
        prefixed = "为这个句子生成表示以用于检索相关文章：" + query
        return self._model.encode(prefixed, normalize_embeddings=True).tolist()

    async def _aget_query_embedding(self, query: str) -> List[float]:
        return self._get_query_embedding(query)

    def embed_query(self, text: str) -> List[float]:
        """为查询文本添加 BGE 要求的前缀指令（公开方法）"""
        return self._get_query_embedding(text)
