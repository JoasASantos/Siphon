"""DOCX to Markdown converter."""

from __future__ import annotations

from . import register
from .base import BaseConverter
from ..utils import clean_markdown, make_table

try:
    from docx import Document
    from docx.oxml.ns import qn

    HAS_DOCX = True
except ImportError:
    HAS_DOCX = False


class DocxConverter(BaseConverter):
    name = "docx"
    supported_extensions = [".docx"]
    supported_mimetypes = [
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    ]

    def convert(self, source: str, **options) -> str:
        if not HAS_DOCX:
            raise ImportError(
                "DOCX support requires python-docx. Install with: pip install siphon-md[docs]"
            )

        doc = Document(source)
        parts: list[str] = []

        for element in doc.element.body:
            tag = element.tag.split("}")[-1] if "}" in element.tag else element.tag

            if tag == "p":
                md = self._convert_paragraph(element, doc)
                if md is not None:
                    parts.append(md)
            elif tag == "tbl":
                parts.append(self._convert_table(element))

        return clean_markdown("\n\n".join(parts))

    def _convert_paragraph(self, element, doc: Document) -> str | None:
        from docx.text.paragraph import Paragraph

        para = Paragraph(element, doc)
        text = para.text.strip()
        if not text:
            return ""

        style_name = (para.style.name or "").lower() if para.style else ""

        # Heading detection
        if style_name.startswith("heading"):
            try:
                level = int(style_name.replace("heading", "").strip())
                level = min(max(level, 1), 6)
            except ValueError:
                level = 2
            return f"{'#' * level} {text}"

        if style_name == "title":
            return f"# {text}"

        # List detection
        numPr = element.find(qn("w:pPr"))
        if numPr is not None and numPr.find(qn("w:numPr")) is not None:
            return f"- {text}"

        # Inline formatting
        md_text = self._convert_runs(para)
        return md_text

    def _convert_runs(self, para) -> str:
        parts = []
        for run in para.runs:
            text = run.text
            if not text:
                continue
            if run.bold and run.italic:
                text = f"***{text}***"
            elif run.bold:
                text = f"**{text}**"
            elif run.italic:
                text = f"*{text}*"
            if getattr(run.font, "name", None) and "mono" in run.font.name.lower():
                text = f"`{text}`"
            parts.append(text)
        return "".join(parts) or para.text

    def _convert_table(self, element) -> str:
        from docx.table import Table as DocxTable
        # Build a raw Table object from the element
        table = DocxTable(element, None)
        rows_data = []
        for row in table.rows:
            row_cells = [cell.text.strip() for cell in row.cells]
            rows_data.append(row_cells)

        if not rows_data:
            return ""

        headers = rows_data[0]
        data = rows_data[1:] if len(rows_data) > 1 else []
        return make_table(headers, data)


if HAS_DOCX:
    register(DocxConverter())
