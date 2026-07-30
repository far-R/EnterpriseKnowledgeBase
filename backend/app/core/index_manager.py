"""索引管理器 - 基于 Chroma 的向量索引构建、增量更新、重建"""

import os
import hashlib
import json
from typing import List, Optional
from datetime import datetime

import chromadb
from chromadb import Collection
from chromadb.errors import InvalidCollectionException
from llama_index.core.schema import TextNode

from app.config import settings


class IndexManager:
    """索引管理器"""

    def __init__(self, embed_model, chroma_path: str = None):
        self.embed_model = embed_model
        self.chroma_path = chroma_path or settings.chroma_persist_dir
        os.makedirs(self.chroma_path, exist_ok=True)
        self.client = chromadb.PersistentClient(path=self.chroma_path)

    def get_or_create_collection(self, category_id: str = "default") -> Collection:
        """获取或创建 Chroma Collection"""
        collection_name = f"kb_{category_id}"
        try:
            return self.client.get_collection(collection_name)
        except (ValueError, InvalidCollectionException):
            return self.client.create_collection(
                name=collection_name,
                metadata={"category_id": category_id, "created_at": datetime.now().isoformat()},
            )

    def delete_collection(self, category_id: str):
        """删除指定分类的 Collection"""
        collection_name = f"kb_{category_id}"
        try:
            self.client.delete_collection(collection_name)
        except (ValueError, InvalidCollectionException):
            pass

    def _generate_chunk_id(self, doc_id: str, chunk_index: int) -> str:
        """生成切片唯一 ID"""
        raw = f"{doc_id}_{chunk_index}"
        return hashlib.md5(raw.encode()).hexdigest()

    def add_document(
        self,
        doc_id: str,
        nodes: List[TextNode],
        category: str = "default",
        metadata_extra: dict = None,
    ):
        """将文档切片加入索引"""
        collection = self.get_or_create_collection(category)
        ids = []
        texts = []
        metadatas = []
        embeddings_list = []

        for i, node in enumerate(nodes):
            chunk_id = self._generate_chunk_id(doc_id, i)
            ids.append(chunk_id)

            text = node.text or node.get_content()
            texts.append(text)

            meta = {
                "document_id": doc_id,
                "chunk_index": i,
                "category": category,
            }
            if metadata_extra:
                meta.update(metadata_extra)
            if node.metadata:
                meta.update({k: str(v) for k, v in node.metadata.items() if isinstance(v, (str, int, float))})
            metadatas.append(meta)

            # 生成向量
            emb = self.embed_model._get_text_embedding(text)
            embeddings_list.append(emb)

        # 批量写入 Chroma
        collection.add(
            ids=ids,
            documents=texts,
            embeddings=embeddings_list,
            metadatas=metadatas,
        )
        return len(nodes)

    def delete_document(self, doc_id: str, category: str = "default"):
        """从索引中删除文档"""
        collection = self.get_or_create_collection(category)
        # 查询所有属于该文档的记录
        results = collection.get(where={"document_id": doc_id})
        if results and results.get("ids"):
            collection.delete(ids=results["ids"])
            return len(results["ids"])
        return 0

    def move_document(self, doc_id: str, from_category: str, to_category: str) -> int:
        """把文档的全部切片从一个分类集合迁移到另一个

        检索是按 collection（即分类）过滤的，所以改文档分类必须同步搬向量，
        否则会出现"列表已换分类、检索仍从旧分类命中"的不一致。
        这里复用已有向量，不重新做 embedding。
        """
        if from_category == to_category:
            return 0

        src = self.get_or_create_collection(from_category)
        results = src.get(
            where={"document_id": doc_id},
            include=["documents", "embeddings", "metadatas"],
        )
        ids = results.get("ids") or []
        if len(ids) == 0:
            return 0

        metadatas = []
        for meta in results.get("metadatas") or []:
            meta = dict(meta or {})
            meta["category"] = to_category
            metadatas.append(meta)

        dst = self.get_or_create_collection(to_category)
        dst.add(
            ids=ids,
            documents=results.get("documents"),
            embeddings=results.get("embeddings"),
            metadatas=metadatas,
        )
        src.delete(ids=ids)
        return len(ids)

    def rebuild_index(self, category: str = "default"):
        """重建索引（删除后重建 Collection）"""
        self.delete_collection(category)
        return self.get_or_create_collection(category)

    def clean_orphan_vectors(self, valid_doc_ids: set = None):
        """清理无对应文档的孤立向量（遍历所有 Collection）

        Args:
            valid_doc_ids: 有效的文档 ID 集合，如果提供则会清理不在此集合中的切片
        """
        collection_names = self.client.list_collections()
        cleaned = 0
        for col_name in collection_names:
            col = self.client.get_collection(str(col_name))
            all_data = col.get()
            if not all_data or not all_data.get("ids"):
                continue

            to_delete = []
            for i, meta in enumerate(all_data.get("metadatas", [])):
                # 清理 document_id 为空的记录
                if meta is None or not meta.get("document_id"):
                    to_delete.append(all_data["ids"][i])
                # 如果提供了有效文档 ID 集合，清理不在集合中的切片
                elif valid_doc_ids is not None and meta.get("document_id") not in valid_doc_ids:
                    to_delete.append(all_data["ids"][i])

            if to_delete:
                col.delete(ids=to_delete)
                cleaned += len(to_delete)
        return cleaned

    def get_index_status(self) -> dict:
        """获取索引状态"""
        collection_names = self.client.list_collections()
        total_chunks = 0
        categories = []
        for col_name in collection_names:
            col = self.client.get_collection(col_name)
            count = len(col.get()["ids"])
            total_chunks += count
            cat_id = col.metadata.get("category_id", "unknown") if col.metadata else "unknown"
            categories.append({"category_id": cat_id, "chunks": count})
        return {
            "total_collections": len(collection_names),
            "total_chunks": total_chunks,
            "categories": categories,
        }
