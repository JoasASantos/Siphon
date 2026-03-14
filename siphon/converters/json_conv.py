"""JSON to Markdown converter."""

from __future__ import annotations

import json

from . import register
from .base import BaseConverter
from ..utils import clean_markdown, make_table, read_text_file


class JsonConverter(BaseConverter):
    name = "json"
    supported_extensions = [".json", ".jsonl"]
    supported_mimetypes = ["application/json"]

    def convert(self, source: str, **options) -> str:
        text = read_text_file(source)

        # Handle JSONL (newline-delimited JSON)
        if source.endswith(".jsonl"):
            records = []
            for line in text.strip().splitlines():
                line = line.strip()
                if line:
                    records.append(json.loads(line))
            data = records
        else:
            data = json.loads(text)

        # If it's an array of flat objects, render as table
        if isinstance(data, list) and data and all(isinstance(r, dict) for r in data):
            if all(_is_flat(r) for r in data):
                return _table_from_records(data, source)

        # Otherwise, fenced code block
        pretty = json.dumps(data, indent=2, ensure_ascii=False)
        md = f"```json\n{pretty}\n```\n"
        return clean_markdown(md)


def _is_flat(d: dict) -> bool:
    """Check if dict has only scalar values."""
    return all(not isinstance(v, (dict, list)) for v in d.values())


def _table_from_records(records: list[dict], source: str) -> str:
    all_keys: list[str] = []
    seen = set()
    for r in records:
        for k in r:
            if k not in seen:
                all_keys.append(k)
                seen.add(k)

    rows = [[str(r.get(k, "")) for k in all_keys] for r in records]

    from pathlib import Path

    md = f"# {Path(source).stem}\n\n"
    md += make_table(all_keys, rows) + "\n"
    return clean_markdown(md)


register(JsonConverter())
