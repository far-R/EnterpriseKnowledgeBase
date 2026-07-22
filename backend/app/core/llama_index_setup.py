"""LlamaIndex 全局初始化"""

from llama_index.core import Settings

from app.config import settings
from app.core.embedding_model import BGEEmbedding


def init_llama_index():
    """初始化 LlamaIndex 全局配置

    设置 Embedding 模型、分块参数等全局默认值。
    注意：LLM 使用 DeepSeek API，不在本地初始化 LlamaIndex LLM。
    """
    # 初始化 Embedding 模型
    embed_model = BGEEmbedding(
        model_name=settings.embedding_model_name,
        model_path=settings.embedding_model_path,
        device="cpu",
    )

    # 设置 LlamaIndex 全局 Settings
    Settings.embed_model = embed_model
    Settings.chunk_size = settings.chunk_size
    Settings.chunk_overlap = settings.chunk_overlap
    Settings.disable_telemetry = True

    print(f"[LlamaIndex] 初始化完成")
    print(f"  Embedding 模型: {settings.embedding_model_name}")
    print(f"  切片大小: {settings.chunk_size}, 重叠: {settings.chunk_overlap}")

    return embed_model


# 全局单例
_embed_model = None


def get_embed_model() -> BGEEmbedding:
    global _embed_model
    if _embed_model is None:
        _embed_model = init_llama_index()
    return _embed_model
