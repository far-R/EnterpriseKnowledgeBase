"""DeepSeek API 调用封装 - 异步 + 重试机制"""

import time
from typing import List, Optional

import httpx


class LLMClient:
    """大模型 API 调用客户端"""

    def __init__(self, api_key: str, model: str = "deepseek-chat"):
        self.api_key = api_key
        self.model = model
        self.base_url = "https://api.deepseek.com/v1"
        self.client = httpx.AsyncClient(timeout=60)
        self._stats = {"total_calls": 0, "total_tokens": 0, "errors": 0}

    async def call(
        self,
        messages: List[dict],
        temperature: float = 0.1,
        max_tokens: int = 2048,
    ) -> str:
        """调用 DeepSeek API"""
        self._stats["total_calls"] += 1
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        try:
            response = await self.client.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload,
            )
            response.raise_for_status()
            data = response.json()
            usage = data.get("usage", {})
            self._stats["total_tokens"] += usage.get("total_tokens", 0)
            return data["choices"][0]["message"]["content"]
        except Exception as e:
            self._stats["errors"] += 1
            raise RuntimeError(f"DeepSeek API 调用失败: {e}")

    async def call_with_retry(
        self,
        messages: List[dict],
        temperature: float = 0.1,
        max_retries: int = 3,
    ) -> str:
        """带重试机制的 API 调用"""
        last_error = None
        for attempt in range(max_retries):
            try:
                return await self.call(messages, temperature)
            except Exception as e:
                last_error = e
                if attempt < max_retries - 1:
                    wait = 2 ** attempt
                    print(f"[LLM] 调用失败，{wait}s 后重试 ({attempt+1}/{max_retries})")
                    time.sleep(wait)
        raise RuntimeError(f"DeepSeek API 调用在 {max_retries} 次重试后仍失败: {last_error}")

    async def close(self):
        await self.client.aclose()

    def get_stats(self) -> dict:
        return dict(self._stats)
