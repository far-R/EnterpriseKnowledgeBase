"""文档切片逻辑 - 基于 LlamaIndex SentenceSplitter"""

from typing import List

from llama_index.core import Document as LlamaDocument
from llama_index.core.node_parser import SentenceSplitter
from llama_index.core.schema import TextNode


class KnowledgeTextSplitter:
    """知识库文档切片器"""

    def __init__(self, chunk_size: int = 512, chunk_overlap: int = 102):
        self.splitter = SentenceSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            paragraph_separator="\n\n",
            include_metadata=True,
        )

    def split_document(self, document: LlamaDocument) -> List[TextNode]:
        """对单个文档进行切片，返回 TextNode 列表"""
        return self.splitter.get_nodes_from_documents([document])

    def split_text(self, text: str) -> List[str]:
        """直接对文本切片，返回字符串列表"""
        doc = LlamaDocument(text=text)
        nodes = self.splitter.get_nodes_from_documents([doc])
        return [node.text for node in nodes]

    @property
    def params(self) -> dict:
        return {
            "chunk_size": self.splitter.chunk_size,
            "chunk_overlap": self.splitter.chunk_overlap,
        }
