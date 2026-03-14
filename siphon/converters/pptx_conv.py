"""PPTX (PowerPoint) to Markdown converter."""

from __future__ import annotations

from . import register
from .base import BaseConverter
from ..utils import clean_markdown, make_table

try:
    from pptx import Presentation

    HAS_PPTX = True
except ImportError:
    HAS_PPTX = False


class PptxConverter(BaseConverter):
    name = "pptx"
    supported_extensions = [".pptx"]
    supported_mimetypes = [
        "application/vnd.openxmlformats-officedocument.presentationml.presentation"
    ]

    def convert(self, source: str, **options) -> str:
        if not HAS_PPTX:
            raise ImportError(
                "PPTX support requires python-pptx. Install with: pip install siphon-md[docs]"
            )

        prs = Presentation(source)
        parts: list[str] = []

        for i, slide in enumerate(prs.slides, 1):
            title = self._get_slide_title(slide)
            heading = f"## Slide {i}" if not title else f"## Slide {i}: {title}"
            parts.append(heading)

            slide_content = []
            for shape in slide.shapes:
                if shape.has_text_frame:
                    for para in shape.text_frame.paragraphs:
                        text = para.text.strip()
                        if text and text != title:
                            slide_content.append(text)

                if shape.has_table:
                    slide_content.append(self._convert_table(shape.table))

            if slide_content:
                parts.append("\n\n".join(slide_content))

            # Slide notes
            if slide.has_notes_slide and slide.notes_slide.notes_text_frame:
                notes = slide.notes_slide.notes_text_frame.text.strip()
                if notes:
                    parts.append(f"> **Notes:** {notes}")

        return clean_markdown("\n\n".join(parts))

    def _get_slide_title(self, slide) -> str:
        if slide.shapes.title:
            return slide.shapes.title.text.strip()
        return ""

    def _convert_table(self, table) -> str:
        rows_data = []
        for row in table.rows:
            cells = [cell.text.strip() for cell in row.cells]
            rows_data.append(cells)

        if not rows_data:
            return ""

        headers = rows_data[0]
        data = rows_data[1:] if len(rows_data) > 1 else []
        return make_table(headers, data)


if HAS_PPTX:
    register(PptxConverter())
