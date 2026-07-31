"""知识库路由链 - 自动模式下由小模型决定去哪些分类检索

形态是「路由链」而非 agent 工具循环：选库本质上是一次分类决策，
单次结构化调用即可完成，不需要多轮往返带来的额外延迟和失败面。

设计要点：路由只影响检索范围，绝不能让问答整体失败。
解析异常、返回空、返回非法 ID 三种情况一律回退全库检索。
"""

import json
import re
from typing import List, Optional

from langchain_core.prompts import ChatPromptTemplate

from app.core.llm_client import LLMClient

ROUTER_SYSTEM_PROMPT = """你是企业知识库的检索路由器。根据用户问题，判断应该在哪些知识库分类中检索。

可选的知识库分类如下（层级用 / 分隔）：
{catalog}

规则：
1. 选择与问题最相关的分类，可以选多个，但不要超过 3 个
2. 选择父分类表示检索它及其全部子分类，范围更大
3. 若问题明确指向某个子分类，就选那个子分类，不要选父分类
4. 若问题过于宽泛、或无法判断该去哪个分类，返回空列表表示检索全部
5. 只能使用上面列出的分类 ID，不要编造

严格只输出 JSON，不要任何解释或代码块标记，格式：
{{"category_ids": ["分类ID", ...], "reason": "一句话说明理由"}}"""

ROUTER_PROMPT = ChatPromptTemplate.from_messages([
    ("system", ROUTER_SYSTEM_PROMPT),
    ("human", "用户问题：{question}"),
])


def _format_catalog(summary: List[dict]) -> str:
    """把分类摘要拼成给模型看的目录"""
    lines = []
    for item in summary:
        desc = item.get("description") or ""
        suffix = f"，说明：{desc}" if desc else ""
        lines.append(
            f"- ID={item['id']}｜路径={item['path']}｜文档数={item['doc_count']}{suffix}"
        )
    return "\n".join(lines)


def _extract_json(text: str) -> Optional[dict]:
    """从模型输出里抽出 JSON 对象

    小模型偶尔会套 ```json 代码块或前后带说明文字，
    所以先直接解析，失败再退化为正则截取第一个 {...}。
    """
    if not text:
        return None

    cleaned = text.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
    cleaned = re.sub(r"\s*```$", "", cleaned)

    try:
        parsed = json.loads(cleaned)
        return parsed if isinstance(parsed, dict) else None
    except json.JSONDecodeError:
        pass

    match = re.search(r"\{.*\}", cleaned, re.DOTALL)
    if not match:
        return None
    try:
        parsed = json.loads(match.group(0))
        return parsed if isinstance(parsed, dict) else None
    except json.JSONDecodeError:
        return None


class RoutingDecision:
    """路由决策结果"""

    def __init__(self, category_ids: Optional[List[str]], reason: str,
                 mode: str = "auto", fallback: bool = False):
        # None 表示不限定范围（检索全部有权访问的分类）
        self.category_ids = category_ids
        self.reason = reason
        self.mode = mode
        self.fallback = fallback

    def to_dict(self) -> dict:
        return {
            "mode": self.mode,
            "category_ids": self.category_ids,
            "reason": self.reason,
            "fallback": self.fallback,
        }


class KnowledgeRouter:
    """知识库路由器"""

    MAX_PICKS = 3

    def __init__(self, llm_client: LLMClient):
        self.llm_client = llm_client

    async def route(self, question: str, summary: List[dict]) -> RoutingDecision:
        """决定检索哪些分类；任何异常都回退为全库检索"""
        if not summary:
            return RoutingDecision(None, "知识库中暂无可检索的分类，检索全部", fallback=True)

        messages = ROUTER_PROMPT.format_messages(
            catalog=_format_catalog(summary),
            question=question,
        )

        try:
            raw = await self.llm_client.call(messages)
        except Exception as e:
            return RoutingDecision(None, f"路由调用失败，回退检索全部：{e}", fallback=True)

        parsed = _extract_json(raw)
        if parsed is None:
            return RoutingDecision(None, "路由输出无法解析，回退检索全部", fallback=True)

        picked = parsed.get("category_ids")
        reason = str(parsed.get("reason") or "").strip()
        if not isinstance(picked, list):
            return RoutingDecision(None, "路由输出格式异常，回退检索全部", fallback=True)

        # 只保留目录里真实存在的 ID，挡掉模型编造的分类
        valid_ids = {item["id"] for item in summary}
        selected = []
        for cat_id in picked:
            if isinstance(cat_id, str) and cat_id in valid_ids and cat_id not in selected:
                selected.append(cat_id)

        if not selected:
            return RoutingDecision(
                None,
                reason or "问题较宽泛，检索全部知识库",
                fallback=True,
            )

        selected = selected[:self.MAX_PICKS]
        name_of = {item["id"]: item["path"] for item in summary}
        picked_names = "、".join(name_of.get(cid, cid) for cid in selected)
        return RoutingDecision(
            selected,
            reason or f"命中知识库：{picked_names}",
        )
