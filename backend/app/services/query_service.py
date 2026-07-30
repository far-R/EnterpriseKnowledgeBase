"""问答服务"""

import uuid
from typing import List, Optional
from datetime import datetime

from app.config import settings
from app.core.llama_index_setup import get_embed_model
from app.core.llm_client import LLMClient
from app.core.retriever import HybridRetriever
from app.core.query_engine import KnowledgeQueryEngine
from app.utils.file_utils import FileUtils
from app.services.settings_service import SettingsService


class QueryService:
    """问答服务"""

    def __init__(self):
        embed_model = get_embed_model()
        import chromadb
        chroma_client = chromadb.PersistentClient(path=settings.chroma_persist_dir)

        # 从配置文件读取动态参数
        self.settings_service = SettingsService()
        deepseek_model = self.settings_service.get_setting("qa", "deepseek_model", settings.deepseek_model)
        retrieval_top_k = self.settings_service.get_setting("retrieval", "retrieval_top_k", 5)
        alpha = self.settings_service.get_setting("retrieval", "alpha", 0.6)
        max_history_turns = self.settings_service.get_setting("qa", "max_history_turns", 10)
        summarize_max_chars = self.settings_service.get_setting("qa", "summarize_max_chars", 8000)

        self.llm_client = LLMClient(
            api_key=settings.deepseek_api_key,
            model=deepseek_model,
        )
        self.retriever = HybridRetriever(embed_model, chroma_client)
        self.engine = KnowledgeQueryEngine(
            self.retriever,
            self.llm_client,
            retrieval_top_k=retrieval_top_k,
            alpha=alpha,
            max_history_turns=max_history_turns,
            summarize_max_chars=summarize_max_chars,
        )
        self.file_utils = FileUtils()

    async def ask(self, question: str, user_id: str = "",
                  category_ids: Optional[List[str]] = None) -> dict:
        """单轮问答"""
        result = await self.engine.ask(
            question=question,
            user_id=user_id,
            category_ids=category_ids,
        )
        # 记录问答日志
        self._log_query(user_id, question, result)
        return result.to_dict()

    async def chat(self, question: str, user_id: str = "",
                   history: Optional[List[dict]] = None,
                   session_id: str = "",
                   category_ids: Optional[List[str]] = None) -> dict:
        """多轮对话"""
        result = await self.engine.chat(
            question=question,
            history=history,
            user_id=user_id,
            category_ids=category_ids,
        )
        result.session_id = session_id or uuid.uuid4().hex[:12]
        self._log_query(user_id, question, result)
        return result.to_dict()

    async def summarize(self, document_ids: List[str],
                        category: str = "default") -> dict:
        """文档总结"""
        answer = await self.engine.summarize(document_ids, category)
        return {"answer": answer, "document_ids": document_ids}

    def get_history(self, user_id: str = "", page: int = 1,
                    page_size: int = 20) -> dict:
        """获取问答历史"""
        all_logs = self.file_utils.read_json_lines("data/logs/query_log.jsonl")
        if user_id:
            all_logs = [l for l in all_logs if l.get("user_id") == user_id]

        all_logs.sort(key=lambda x: x.get("created_at", ""), reverse=True)
        total = len(all_logs)
        start = (page - 1) * page_size
        end = start + page_size

        return {
            "items": all_logs[start:end],
            "total": total,
            "page": page,
            "page_size": page_size,
        }

    def delete_history(self, log_id: str) -> bool:
        """删除问答记录"""
        return self.file_utils.delete_json_line("data/logs/query_log.jsonl", log_id)

    def _log_query(self, user_id: str, question: str, result):
        """记录问答日志"""
        try:
            log_entry = {
                "id": f"q_{uuid.uuid4().hex[:8]}",
                "user_id": user_id,
                "question": question,
                "answer": result.answer[:500],
                "source_docs": ", ".join(
                    s.get("document_name", "") for s in (result.sources or [])
                ),
                "created_at": datetime.now().isoformat(),
            }
            self.file_utils.append_json_line("data/logs/query_log.jsonl", log_entry)
        except Exception as e:
            print(f"[QueryService] 记录日志失败: {e}")
