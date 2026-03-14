"""XLSX/Excel to Markdown converter."""

from __future__ import annotations

from . import register
from .base import BaseConverter
from ..utils import clean_markdown, make_table

try:
    from openpyxl import load_workbook

    HAS_OPENPYXL = True
except ImportError:
    HAS_OPENPYXL = False


class XlsxConverter(BaseConverter):
    name = "xlsx"
    supported_extensions = [".xlsx"]
    supported_mimetypes = [
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    ]

    def convert(self, source: str, **options) -> str:
        if not HAS_OPENPYXL:
            raise ImportError(
                "XLSX support requires openpyxl. Install with: pip install siphon-md[docs]"
            )

        wb = load_workbook(source, read_only=True, data_only=True)
        parts: list[str] = []

        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]
            rows = list(ws.iter_rows(values_only=True))
            if not rows:
                continue

            parts.append(f"## {sheet_name}")

            # First row as headers
            headers = [str(c) if c is not None else "" for c in rows[0]]
            data = [
                [str(c) if c is not None else "" for c in row]
                for row in rows[1:]
            ]
            parts.append(make_table(headers, data))

        wb.close()

        if not parts:
            return "_Empty workbook._\n"

        return clean_markdown("\n\n".join(parts))


if HAS_OPENPYXL:
    register(XlsxConverter())
