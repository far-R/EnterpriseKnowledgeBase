"""混合检索器 - 语义检索 + 关键词检索 + 混合加权"""

import re
from typing import List, Optional
from datetime import datetime

import chromadb
import jieba

from app.config import settings


class SearchResult:
    """检索结果"""
    def __init__(self, document_id: str, document_name: str, chunk_text: str,
                 score: float, chunk_index: int = 0, file_type: str = "",
                 upload_time: str = "", category: str = ""):
        self.document_id = document_id
        self.document_name = document_name
        self.chunk_text = chunk_text
        self.score = score
        self.chunk_index = chunk_index
        self.file_type = file_type
        self.upload_time = upload_time
        self.category = category

    def to_dict(self) -> dict:
        return {
            "document_id": self.document_id,
            "document_name": self.document_name,
            "chunk_text": self.chunk_text[:300],
            "score": round(self.score, 4),
            "chunk_index": self.chunk_index,
            "file_type": self.file_type,
            "upload_time": self.upload_time,
            "category": self.category,
        }


class HybridRetriever:
    """混合检索器 - 语义 + 关键词混合"""

    def __init__(self, embed_model, chroma_client: chromadb.PersistentClient):
        self.embed_model = embed_model
        self.chroma_client = chroma_client

    def _get_collections_for_user(self, category_ids: Optional[List[str]] = None) -> List[str]:
        """获取用户有权限访问的 Collection 列表"""
        # Chroma v0.6+ 中 list_collections 返回字符串列表（集合名）
        collection_names: List[str] = self.chroma_client.list_collections()
        if not category_ids:
            return collection_names

        # 按 category_id 筛选：需要 get_collection 来读取 metadata
        filtered = []
        for name in collection_names:
            try:
                col = self.chroma_client.get_collection(name)
                cat_id = col.metadata.get("category_id") if col.metadata else None
                if cat_id in category_ids:
                    filtered.append(name)
            except Exception:
                continue
        return filtered

    def semantic_search(
        self,
        query: str,
        top_k: int = 10,
        category_ids: Optional[List[str]] = None,
    ) -> List[SearchResult]:
        """纯语义检索"""
        query_embedding = self.embed_model.embed_query(query)
        collection_names = self._get_collections_for_user(category_ids)

        all_results = []
        for col_name in collection_names:
            try:
                col = self.chroma_client.get_collection(col_name)
                results = col.query(
                    query_embeddings=[query_embedding],
                    n_results=top_k,
                )
                if results and results.get("ids") and results["ids"][0]:
                    for i, doc_id in enumerate(results["ids"][0]):
                        meta = {}
                        if results.get("metadatas") and results["metadatas"][0]:
                            meta = results["metadatas"][0][i] or {}
                        all_results.append(SearchResult(
                            document_id=meta.get("document_id", ""),
                            document_name=meta.get("document_name", ""),
                            chunk_text=results["documents"][0][i] if results.get("documents") else "",
                            score=1.0 - (results["distances"][0][i] if results.get("distances") else 0),
                            chunk_index=int(meta.get("chunk_index", 0)),
                            file_type=meta.get("file_type", ""),
                            upload_time=meta.get("upload_time", ""),
                            category=meta.get("category", ""),
                        ))
            except ValueError:
                continue

        all_results.sort(key=lambda r: r.score, reverse=True)
        return all_results[:top_k]

    def keyword_search(
        self,
        query: str,
        top_k: int = 10,
        category_ids: Optional[List[str]] = None,
    ) -> List[SearchResult]:
        """关键词检索（基于 jieba 分词 + Chroma 文本过滤）"""
        # 分词
        words = jieba.lcut(query)
        keywords = [w for w in words if len(w.strip()) > 1]

        collection_names = self._get_collections_for_user(category_ids)
        all_results = []

        for col_name in collection_names:
            try:
                col = self.chroma_client.get_collection(col_name)
                # 获取所有数据做关键词匹配
                all_data = col.get()
                if not all_data or not all_data.get("ids"):
                    continue

                for i, doc_id in enumerate(all_data["ids"]):
                    doc_text = all_data["documents"][i] if all_data.get("documents") else ""
                    meta = all_data["metadatas"][i] if all_data.get("metadatas") else {}

                    # 计算关键词匹配得分
                    score = 0
                    for kw in keywords:
                        count = doc_text.lower().count(kw.lower())
                        score += count
                    if score > 0:
                        all_results.append(SearchResult(
                            document_id=meta.get("document_id", ""),
                            document_name=meta.get("document_name", ""),
                            chunk_text=doc_text,
                            score=score / (len(keywords) + 1),
                            chunk_index=int(meta.get("chunk_index", 0)),
                            file_type=meta.get("file_type", ""),
                            upload_time=meta.get("upload_time", ""),
                            category=meta.get("category", ""),
                        ))
            except ValueError:
                continue

        all_results.sort(key=lambda r: r.score, reverse=True)
        return all_results[:top_k]

    def hybrid_search(
        self,
        query: str,
        top_k: int = 10,
        alpha: float = 0.6,
        category_ids: Optional[List[str]] = None,
    ) -> List[SearchResult]:
        """混合检索：语义得分 * alpha + 关键词得分 * (1-alpha)"""
        semantic_results = self.semantic_search(query, top_k * 2, category_ids)
        keyword_results = self.keyword_search(query, top_k * 2, category_ids)

        # 融合得分
        score_map = {}
        for r in semantic_results:
            key = f"{r.document_id}_{r.chunk_index}"
            score_map[key] = {"result": r, "semantic": r.score, "keyword": 0}

        for r in keyword_results:
            key = f"{r.document_id}_{r.chunk_index}"
            if key in score_map:
                score_map[key]["keyword"] = r.score
            else:
                score_map[key] = {"result": r, "semantic": 0, "keyword": r.score}

        # 计算加权得分
        merged = []
        for key, item in score_map.items():
            item["result"].score = alpha * item["semantic"] + (1 - alpha) * item["keyword"]
            merged.append(item["result"])

        merged.sort(key=lambda r: r.score, reverse=True)
        return merged[:top_k]
