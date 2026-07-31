"""DeepSeek 调用封装 - 基于 LangChain ChatDeepSeek"""

from typing import List, Union

from langchain_core.messages import (
    AIMessage,
    BaseMessage,
    HumanMessage,
    SystemMessage,
)
from langchain_deepseek import ChatDeepSeek


_ROLE_TO_MESSAGE = {
    "system": SystemMessage,
    "user": HumanMessage,
    "human": HumanMessage,
    "assistant": AIMessage,
    "ai": AIMessage,
}


def to_lc_messages(messages: List[Union[dict, BaseMessage]]) -> List[BaseMessage]:
    """把 {"role": ..., "content": ...} 转成 LangChain 消息对象

    多轮对话的 history 由前端以 dict 形式传入，这里统一收口转换。
    """
    converted: List[BaseMessage] = []
    for msg in messages or []:
        if isinstance(msg, BaseMessage):
            converted.append(msg)
            continue
        role = (msg.get("role") or "user").lower()
        content = msg.get("content") or ""
        converted.append(_ROLE_TO_MESSAGE.get(role, HumanMessage)(content=content))
    return converted


class LLMClient:
    """大模型调用客户端"""

    def __init__(
        self,
        api_key: str,
        model: str = "deepseek-v4-flash",
        temperature: float = 0.1,
        max_tokens: int = 2048,
        max_retries: int = 3,
        timeout: int = 60,
    ):
        self.model = model
        # max_retries 由 SDK 内部做异步退避重试，不会像 time.sleep 那样阻塞事件循环
        self.llm = ChatDeepSeek(
            model=model,
            api_key=api_key,
            temperature=temperature,
            max_tokens=max_tokens,
            max_retries=max_retries,
            timeout=timeout,
        )

    async def call(self, messages: List[Union[dict, BaseMessage]]) -> str:
        """调用模型并返回文本内容"""
        try:
            response = await self.llm.ainvoke(to_lc_messages(messages))
        except Exception as e:
            raise RuntimeError(f"DeepSeek API 调用失败: {e}")

        content = response.content
        if isinstance(content, list):
            # 部分模型会返回分段内容块，拼接为纯文本
            parts = [
                block.get("text", "") if isinstance(block, dict) else str(block)
                for block in content
            ]
            return "".join(parts)
        return content

    async def call_with_retry(self, messages: List[Union[dict, BaseMessage]]) -> str:
        """兼容旧调用点；重试已由 ChatDeepSeek 的 max_retries 承担"""
        return await self.call(messages)
