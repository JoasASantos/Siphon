"""XML to Markdown converter."""

from __future__ import annotations

import xml.dom.minidom

from . import register
from .base import BaseConverter
from ..utils import clean_markdown, read_text_file


class XmlConverter(BaseConverter):
    name = "xml"
    supported_extensions = [".xml", ".svg", ".rss", ".atom"]
    supported_mimetypes = ["application/xml", "text/xml", "image/svg+xml"]

    def convert(self, source: str, **options) -> str:
        text = read_text_file(source)

        try:
            dom = xml.dom.minidom.parseString(text)
            pretty = dom.toprettyxml(indent="  ")
            # Remove XML declaration line
            lines = pretty.splitlines()
            if lines and lines[0].startswith("<?xml"):
                pretty = "\n".join(lines[1:])
        except Exception:
            pretty = text

        md = f"```xml\n{pretty.strip()}\n```\n"
        return clean_markdown(md)


register(XmlConverter())
