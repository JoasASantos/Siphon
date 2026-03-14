"""HTML file to Markdown converter."""

from __future__ import annotations

from bs4 import BeautifulSoup
from markdownify import markdownify

from . import register
from .base import BaseConverter
from ..utils import clean_markdown, read_text_file

# Tags to strip before conversion
STRIP_TAGS = ["script", "style", "nav", "footer", "header", "aside", "noscript", "iframe"]


class HtmlConverter(BaseConverter):
    name = "html"
    supported_extensions = [".html", ".htm", ".xhtml"]
    supported_mimetypes = ["text/html", "application/xhtml+xml"]

    def convert(self, source: str, **options) -> str:
        html_content = read_text_file(source)
        return html_to_markdown(html_content, **options)


def html_to_markdown(html: str, **options) -> str:
    """Convert raw HTML string to Markdown. Used by web and epub converters too."""
    soup = BeautifulSoup(html, "html.parser")

    # Remove unwanted tags
    for tag_name in STRIP_TAGS:
        for tag in soup.find_all(tag_name):
            tag.decompose()

    # Try to extract main content area
    main = soup.find("main") or soup.find("article") or soup.find(role="main")
    target = main if main else soup

    md = markdownify(
        str(target),
        heading_style="ATX",
        bullets="-",
        strip=["img"] if options.get("clean") else None,
    )

    return clean_markdown(md)


register(HtmlConverter())
