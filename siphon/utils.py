"""Shared utilities for Siphon converters."""

from __future__ import annotations

import re
from pathlib import Path


def read_text_file(path: str, fallback_encoding: str = "utf-8") -> str:
    """Read a text file with automatic encoding detection."""
    raw = Path(path).read_bytes()
    try:
        from charset_normalizer import from_bytes

        result = from_bytes(raw).best()
        if result:
            return str(result)
    except ImportError:
        pass
    return raw.decode(fallback_encoding, errors="replace")


def is_url(source: str) -> bool:
    """Check if source looks like a URL."""
    return bool(re.match(r"^https?://", source, re.IGNORECASE))


def clean_markdown(md: str) -> str:
    """Clean up generated markdown: normalize whitespace, strip trailing spaces."""
    lines = md.splitlines()
    cleaned = []
    for line in lines:
        cleaned.append(line.rstrip())
    text = "\n".join(cleaned)
    # Collapse 3+ consecutive blank lines into 2
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip() + "\n"


def make_table(headers: list[str], rows: list[list[str]]) -> str:
    """Build a Markdown table from headers and rows."""
    if not headers:
        return ""

    def escape_pipe(val: str) -> str:
        return str(val).replace("|", "\\|").strip()

    header_line = "| " + " | ".join(escape_pipe(h) for h in headers) + " |"
    separator = "| " + " | ".join("---" for _ in headers) + " |"
    body_lines = []
    for row in rows:
        # Pad row to match header length
        padded = list(row) + [""] * (len(headers) - len(row))
        body_lines.append("| " + " | ".join(escape_pipe(c) for c in padded[:len(headers)]) + " |")
    return "\n".join([header_line, separator] + body_lines)


def sanitize_filename(name: str) -> str:
    """Sanitize a string for use as a filename."""
    return re.sub(r'[<>:"/\\|?*]', "_", name).strip()
