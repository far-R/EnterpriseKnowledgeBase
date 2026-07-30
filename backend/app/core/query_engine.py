"""问答引擎 - RAG 检索增强生成"""

from typing import List, Optional
from datetime import datetime

from app.core.retriever import HybridRetriever, SearchResult
from app.core.llm_client import LLMClient

# 系统 Prompt 模板
SYSTEM_PROMPT = """你是一个企业知识库智能助手。
请根据提供的文档片段内容回答用户的问题。

要求：
1. 仅基于提供的文档内容回答，不要添加外部知识
2. 如果文档内容不足以回答问题，请明确告知"当前知识库中没有找到相关信息"
3. 回答时引用具体文档名称
4. 使用中文回答，语言简洁清晰
5. 对于专业术语，可以补充简短解释

提供的文档片段：
{context_str}
"""

USER_PROMPT = """用户问题：{query_str}"""


class QueryResult:
    """问答结果"""
    def __init__(self, answer: str, sources: List[dict],
                 similar_questions: List[str] = None, session_id: str = ""):
        self.answer = answer
        self.sources = sources
        self.similar_questions = similar_questions or []
        self.session_id = session_id

    def to_dict(self) -> dict:
        return {
            "answer": self.answer,
            "sources": self.sources,
            "similar_questions": self.similar_questions,
            "session_id": self.session_id,
        }


class KnowledgeQueryEngine:
    """知识库问答引擎"""

    def __init__(
        self,
        retriever: HybridRetriever,
        llm_client: LLMClient,
        retrieval_top_k: int = 5,
        alpha: float = 0.6,
        max_history_turns: int = 10,
        summarize_max_chars: int = 8000,
    ):
        self.retriever = retriever
        self.llm_client = llm_client
        self.retrieval_top_k = retrieval_top_k
        self.alpha = alpha
        self.max_history_turns = max_history_turns
        self.summarize_max_chars = summarize_max_chars

    def _build_context(self, results: List[SearchResult]) -> str:
        """将检索结果组装为上下文文本"""
        parts = []
        for i, r in enumerate(results):
            parts.append(
                f"[文档{i+1}] {r.document_name}\n"
                f"内容：{r.chunk_text}\n"
            )
        return "\n---\n".join(parts)

    def _build_sources(self, results: List[SearchResult]) -> List[dict]:
        """将检索结果转为溯源信息"""
        sources = []
        for r in results:
            sources.append({
                "document_name": r.document_name,
                "document_id": r.document_id,
                "chunk_index": r.chunk_index,
                "chunk_text": r.chunk_text[:200],
                "score": round(r.score, 4),
                "upload_time": r.upload_time,
                "category": r.category,
            })
        return sources

    async def ask(
        self,
        question: str,
        user_id: str = "",
        category_ids: Optional[List[str]] = None,
    ) -> QueryResult:
        """单轮问答"""
        # 1. 检索相关文档
        results = self.retriever.hybrid_search(
            query=question,
            top_k=self.retrieval_top_k,
            alpha=self.alpha,
            category_ids=category_ids,
        )

        if not results:
            return QueryResult(
                answer="当前知识库中没有找到相关信息，请尝试更换关键词或上传相关文档。",
                sources=[],
                similar_questions=[],
            )

        # 2. 组装上下文和 Prompt
        context = self._build_context(results)
        system_prompt = SYSTEM_PROMPT.format(context_str=context)
        user_prompt = USER_PROMPT.format(query_str=question)

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]

        # 3. 调用 DeepSeek API
        try:
            answer = await self.llm_client.call_with_retry(messages)
        except RuntimeError as e:
            answer = f"抱歉，AI 服务暂时不可用：{str(e)}"

        # 4. 组装结果
        sources = self._build_sources(results)
        return QueryResult(answer=answer, sources=sources)

    async def chat(
        self,
        question: str,
        history: Optional[List[dict]] = None,
        user_id: str = "",
        category_ids: Optional[List[str]] = None,
    ) -> QueryResult:
        """多轮对话"""
        # 1. 检索相关文档
        results = self.retriever.hybrid_search(
            query=question,
            top_k=self.retrieval_top_k,
            alpha=self.alpha,
            category_ids=category_ids,
        )

        # 2. 组装消息
        messages = []

        if results:
            context = self._build_context(results)
            system_prompt = SYSTEM_PROMPT.format(context_str=context)
            messages.append({"role": "system", "content": system_prompt})
        else:
            messages.append({
                "role": "system",
                "content": "你是一个企业知识库智能助手。请回答用户的问题。如果不知道，请如实告知。",
            })

        # 添加历史对话
        if history:
            for msg in history[-self.max_history_turns:]:  # 最多保留配置的轮数
                messages.append(msg)

        # 添加当前问题
        messages.append({"role": "user", "content": question})

        # 3. 调用 DeepSeek API
        try:
            answer = await self.llm_client.call_with_retry(messages)
        except RuntimeError as e:
            answer = f"抱歉，AI 服务暂时不可用：{str(e)}"

        sources = self._build_sources(results)
        return QueryResult(answer=answer, sources=sources)

    async def summarize(self, document_ids: List[str], category: str = "default") -> str:
        """文档内容总结"""
        # 从索引中获取指定文档的所有切片
        from chromadb import PersistentClient
        client = PersistentClient(path="data/chroma_db")
        collection_name = f"kb_{category}"

        try:
            col = client.get_collection(collection_name)
            all_texts = []
            for doc_id in document_ids:
                results = col.get(where={"document_id": doc_id})
                if results and results.get("documents"):
                    all_texts.extend(results["documents"])

            if not all_texts:
                return "未找到指定文档内容"

            full_text = "\n\n".join(all_texts)
            # 截取前配置的字符数防止 token 超限
            if len(full_text) > self.summarize_max_chars:
                full_text = full_text[:self.summarize_max_chars] + "..."

            messages = [
                {"role": "system", "content": "你是一个文档总结助手。请对以下文档内容进行简洁的总结，提炼核心要点。"},
                {"role": "user", "content": f"请总结以下文档内容：\n{full_text}"},
            ]
            return await self.llm_client.call_with_retry(messages)
        except ValueError:
            return "该分类下暂无索引数据"
