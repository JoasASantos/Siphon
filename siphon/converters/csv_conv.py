"""CSV/TSV to Markdown table converter."""

from __future__ import annotations

import csv
import io

from . import register
from .base import BaseConverter
from ..utils import clean_markdown, make_table, read_text_file


class CsvConverter(BaseConverter):
    name = "csv"
    supported_extensions = [".csv", ".tsv"]
    supported_mimetypes = ["text/csv", "text/tab-separated-values"]

    def convert(self, source: str, **options) -> str:
        text = read_text_file(source)

        # Auto-detect delimiter
        try:
            dialect = csv.Sniffer().sniff(text[:8192])
            delimiter = dialect.delimiter
        except csv.Error:
            delimiter = "," if source.endswith(".csv") else "\t"

        reader = csv.reader(io.StringIO(text), delimiter=delimiter)
        rows = list(reader)

        if not rows:
            return "_Empty file._\n"

        headers = rows[0]
        data = rows[1:]

        md = f"# {_filename(source)}\n\n"
        md += make_table(headers, data) + "\n"
        return clean_markdown(md)


def _filename(path: str) -> str:
    from pathlib import Path

    return Path(path).stem


register(CsvConverter())
