"""PDF to Markdown converter."""

from __future__ import annotations

from . import register
from .base import BaseConverter
from ..utils import clean_markdown

try:
    import pymupdf4llm

    HAS_PYMUPDF4LLM = True
except ImportError:
    HAS_PYMUPDF4LLM = False

try:
    import pymupdf

    HAS_PYMUPDF = True
except ImportError:
    HAS_PYMUPDF = False


class PdfConverter(BaseConverter):
    name = "pdf"
    supported_extensions = [".pdf"]
    supported_mimetypes = ["application/pdf"]

    def convert(self, source: str, **options) -> str:
        if HAS_PYMUPDF4LLM:
            return self._convert_with_llm(source)
        if HAS_PYMUPDF:
            return self._convert_basic(source)
        raise ImportError(
            "PDF support requires pymupdf. Install with: pip install siphon-md[pdf]"
        )

    def _convert_with_llm(self, source: str) -> str:
        md = pymupdf4llm.to_markdown(source)
        return clean_markdown(md)

    def _convert_basic(self, source: str) -> str:
        doc = pymupdf.open(source)
        parts = []
        for i, page in enumerate(doc, 1):
            text = page.get_text()
            if text.strip():
                parts.append(f"## Page {i}\n\n{text.strip()}")
        doc.close()
        return clean_markdown("\n\n".join(parts))


if HAS_PYMUPDF4LLM or HAS_PYMUPDF:
    register(PdfConverter())
