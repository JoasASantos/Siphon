"""EPUB to Markdown converter."""

from __future__ import annotations

from . import register
from .base import BaseConverter
from ..utils import clean_markdown

try:
    import ebooklib
    from ebooklib import epub

    HAS_EBOOKLIB = True
except ImportError:
    HAS_EBOOKLIB = False


class EpubConverter(BaseConverter):
    name = "epub"
    supported_extensions = [".epub"]
    supported_mimetypes = ["application/epub+zip"]

    def convert(self, source: str, **options) -> str:
        if not HAS_EBOOKLIB:
            raise ImportError(
                "EPUB support requires ebooklib. Install with: pip install siphon-md[docs]"
            )

        book = epub.read_epub(source, options={"ignore_ncx": True})
        parts: list[str] = []

        # Extract title
        title = book.get_metadata("DC", "title")
        if title:
            parts.append(f"# {title[0][0]}")

        # Process chapters
        for item in book.get_items_of_type(ebooklib.ITEM_DOCUMENT):
            html_content = item.get_content().decode("utf-8", errors="replace")
            if not html_content.strip():
                continue

            from .html import html_to_markdown

            chapter_md = html_to_markdown(html_content, **options)
            if chapter_md.strip():
                parts.append(chapter_md)

        return clean_markdown("\n\n---\n\n".join(parts))


if HAS_EBOOKLIB:
    register(EpubConverter())
