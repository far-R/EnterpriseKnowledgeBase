"""文档加载、解析、清洗"""

import os
import re
from typing import Optional

from llama_index.core import Document as LlamaDocument


class DocumentProcessor:
    """文档处理器 - 支持多种格式的解析与清洗"""

    SUPPORTED_TYPES = {".pdf", ".docx", ".xlsx", ".txt", ".md", ".html"}

    @classmethod
    def is_supported(cls, filename: str) -> bool:
        ext = os.path.splitext(filename)[1].lower()
        return ext in cls.SUPPORTED_TYPES

    @classmethod
    def load_document(cls, file_path: str) -> Optional[LlamaDocument]:
        """加载文档，返回 LlamaIndex Document 对象"""
        ext = os.path.splitext(file_path)[1].lower()

        if ext == ".txt":
            return cls._load_txt(file_path)
        elif ext == ".md":
            return cls._load_txt(file_path)  # Markdown 也用文本方式加载
        elif ext == ".html":
            return cls._load_html(file_path)
        elif ext == ".pdf":
            return cls._load_pdf(file_path)
        elif ext == ".docx":
            return cls._load_docx(file_path)
        elif ext == ".xlsx":
            return cls._load_xlsx(file_path)
        else:
            raise ValueError(f"不支持的文件格式: {ext}")

    @classmethod
    def _load_txt(cls, file_path: str) -> LlamaDocument:
        with open(file_path, "r", encoding="utf-8", errors="replace") as f:
            text = f.read()
        return LlamaDocument(text=text)

    @classmethod
    def _load_html(cls, file_path: str) -> LlamaDocument:
        """加载 HTML 文件，提取纯文本内容"""
        from bs4 import BeautifulSoup

        with open(file_path, "r", encoding="utf-8", errors="replace") as f:
            html_content = f.read()

        # 使用 BeautifulSoup 解析 HTML
        soup = BeautifulSoup(html_content, "html.parser")

        # 移除 script 和 style 标签
        for script in soup(["script", "style"]):
            script.decompose()

        # 提取文本内容
        text = soup.get_text(separator="\n", strip=True)

        # 清理多余空行
        lines = [line.strip() for line in text.split("\n") if line.strip()]
        cleaned_text = "\n".join(lines)

        return LlamaDocument(text=cleaned_text)

    @classmethod
    def _load_pdf(cls, file_path: str) -> LlamaDocument:
        import fitz  # PyMuPDF
        doc = fitz.open(file_path)
        pages = []
        for page_num, page in enumerate(doc):
            text = page.get_text()
            if text.strip():
                pages.append(f"[第{page_num + 1}页]\n{text}")
        doc.close()
        return LlamaDocument(text="\n\n".join(pages))

    @classmethod
    def _load_docx(cls, file_path: str) -> LlamaDocument:
        from docx import Document
        doc = Document(file_path)
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        return LlamaDocument(text="\n".join(paragraphs))

    @classmethod
    def _load_xlsx(cls, file_path: str) -> LlamaDocument:
        import openpyxl
        wb = openpyxl.load_workbook(file_path, data_only=True)
        all_text = []
        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]
            rows = []
            for row in ws.iter_rows(values_only=True):
                row_text = [str(cell) if cell is not None else "" for cell in row]
                line = " | ".join(row_text).strip()
                if line:
                    rows.append(line)
            if rows:
                all_text.append(f"[工作表: {sheet_name}]\n" + "\n".join(rows))
        wb.close()
        return LlamaDocument(text="\n\n".join(all_text))

    @classmethod
    def clean_text(cls, text: str) -> str:
        """清洗文本 - 去除空白字符、无效格式、水印等"""
        # 替换连续空白
        text = re.sub(r"\s+", " ", text)
        # 去除常见水印关键字行
        watermark_patterns = [
            r"^机密文件[：:].*",
            r"^内部资料.*",
            r"^第\s*\d+\s*页，?共\s*\d+\s*页",
        ]
        lines = text.split("\n")
        cleaned = []
        for line in lines:
            skip = False
            for pattern in watermark_patterns:
                if re.match(pattern, line.strip()):
                    skip = True
                    break
            if not skip:
                cleaned.append(line)
        return "\n".join(cleaned).strip()

    @classmethod
    def extract_title(cls, text: str, filename: str) -> str:
        """从文本中提取标题"""
        lines = text.strip().split("\n")
        for line in lines[:10]:
            line = line.strip()
            if line and len(line) < 100:
                return line
        return filename
