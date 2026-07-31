"""问答服务"""

import uuid
from typing import List, Optional
from datetime import datetime

from app.config import settings
from app.core.llama_index_setup import get_embed_model
from app.core.llm_client import LLMClient
from app.core.retriever import HybridRetriever
from app.core.query_engine import KnowledgeQueryEngine
from app.core.router import KnowledgeRouter, RoutingDecision
from app.utils.file_utils import FileUtils
from app.utils.category_tree import CategoryTree
from app.utils.json_db import JsonDatabase
from app.services.settings_service import SettingsService

# 知识库检索范围模式
KB_MODE_ALL = "all"        # 不限定（受角色权限约束）
KB_MODE_MANUAL = "manual"  # 用户手动指定分类
KB_MODE_AUTO = "auto"      # 由 Router 自动决定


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

        router_model = self.settings_service.get_setting("qa", "router_model", settings.router_model)

        self.llm_client = LLMClient(
            api_key=settings.deepseek_api_key,
            model=deepseek_model,
        )
        # 路由用独立的小模型，与回答模型解耦
        self.router = KnowledgeRouter(
            LLMClient(api_key=settings.deepseek_api_key, model=router_model)
        )
        self.category_tree = CategoryTree()
        self.json_db = JsonDatabase(settings.users_file)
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

    def _allowed_category_ids(self, role: str) -> Optional[List[str]]:
        """角色可访问的分类范围（已展开子孙）

        返回 None 表示不受限（配置为 * 的角色）。
        授权父分类即视为授权其整个子树，与检索时的展开语义保持一致。
        """
        if not role:
            return []
        configured = self.json_db.get_accessible_knowledge_bases(role) or []
        if "*" in configured:
            return None
        return self.category_tree.expand(configured) or []

    def _apply_permission(
        self,
        requested: Optional[List[str]],
        allowed: Optional[List[str]],
    ) -> Optional[List[str]]:
        """把请求范围收敛到角色授权范围内

        requested 为 None 表示「全部」，此时直接落到 allowed。
        """
        if allowed is None:
            return requested
        if requested is None:
            return allowed
        allowed_set = set(allowed)
        return [cat_id for cat_id in requested if cat_id in allowed_set]

    async def _resolve_scope(
        self,
        question: str,
        role: str,
        kb_mode: str,
        category_ids: Optional[List[str]],
    ) -> tuple:
        """解析检索范围，返回 (最终分类 ID 列表, 路由信息)"""
        allowed = self._allowed_category_ids(role)

        if kb_mode == KB_MODE_MANUAL:
            # 手动指定：展开子孙，让「选一级分类」覆盖其整个子树
            expanded = self.category_tree.expand(category_ids)
            decision = RoutingDecision(
                expanded, "用户手动指定检索范围", mode=KB_MODE_MANUAL
            )
        elif kb_mode == KB_MODE_AUTO:
            summary = self.category_tree.summarize(allowed_ids=allowed)
            decision = await self.router.route(question, summary)
            decision.category_ids = self.category_tree.expand(decision.category_ids)
        else:
            decision = RoutingDecision(None, "检索全部知识库", mode=KB_MODE_ALL)

        final_ids = self._apply_permission(decision.category_ids, allowed)
        routing = decision.to_dict()
        routing["effective_category_ids"] = final_ids
        return final_ids, routing

    async def ask(self, question: str, user_id: str = "",
                  category_ids: Optional[List[str]] = None,
                  kb_mode: str = KB_MODE_ALL, role: str = "") -> dict:
        """单轮问答"""
        final_ids, routing = await self._resolve_scope(
            question, role, kb_mode, category_ids
        )
        result = await self.engine.ask(
            question=question,
            user_id=user_id,
            category_ids=final_ids,
            routing=routing,
        )
        # 记录问答日志
        self._log_query(user_id, question, result)
        return result.to_dict()

    async def chat(self, question: str, user_id: str = "",
                   history: Optional[List[dict]] = None,
                   session_id: str = "",
                   category_ids: Optional[List[str]] = None,
                   kb_mode: str = KB_MODE_ALL, role: str = "") -> dict:
        """多轮对话"""
        final_ids, routing = await self._resolve_scope(
            question, role, kb_mode, category_ids
        )
        result = await self.engine.chat(
            question=question,
            history=history,
            user_id=user_id,
            category_ids=final_ids,
            routing=routing,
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
