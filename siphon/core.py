"""Siphon core engine — routes sources to the appropriate converter."""

from __future__ import annotations

import mimetypes
from pathlib import Path

from . import converters
from .converters.base import BaseConverter
from .utils import is_url


# Map --type flag values to file extensions
TYPE_ALIASES: dict[str, str] = {
    "html": ".html",
    "htm": ".html",
    "pdf": ".pdf",
    "docx": ".docx",
    "doc": ".docx",
    "xlsx": ".xlsx",
    "xls": ".xlsx",
    "csv": ".csv",
    "tsv": ".csv",
    "json": ".json",
    "xml": ".xml",
    "yaml": ".yaml",
    "yml": ".yaml",
    "pptx": ".pptx",
    "ppt": ".pptx",
    "epub": ".epub",
    "png": ".png",
    "jpg": ".jpg",
    "jpeg": ".jpeg",
    "gif": ".gif",
    "tiff": ".tiff",
    "bmp": ".bmp",
    "webp": ".webp",
    "web": ".url",
    "url": ".url",
}


class SiphonEngine:
    """Main engine that detects source type and dispatches to converters."""

    def convert(self, source: str, force_type: str | None = None, **options) -> str:
        """Convert a source to Markdown.

        Args:
            source: URL or file path.
            force_type: Override auto-detection (e.g. 'pdf', 'html').
            **options: Passed through to the converter.

        Returns:
            Markdown string.

        Raises:
            ValueError: If no suitable converter is found.
            FileNotFoundError: If file source doesn't exist.
        """
        converter = self._resolve_converter(source, force_type)
        return converter.convert(source, **options)

    def _resolve_converter(self, source: str, force_type: str | None) -> BaseConverter:
        # 1. Force type override
        if force_type:
            ext = TYPE_ALIASES.get(force_type.lower().strip("."))
            if ext:
                conv = converters.get_by_extension(ext)
                if conv:
                    return conv
            # Try by name
            conv = converters.get_by_name(force_type.lower())
            if conv:
                return conv
            raise ValueError(
                f"Unknown type '{force_type}'. Available: {', '.join(sorted(TYPE_ALIASES.keys()))}"
            )

        # 2. URL detection
        if is_url(source):
            conv = converters.get_by_extension(".url")
            if conv:
                return conv
            raise ValueError(
                "Web converter not available. Install with: pip install siphon-md[web]"
            )

        # 3. File extension detection
        path = Path(source)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {source}")

        ext = path.suffix.lower()
        if ext:
            conv = converters.get_by_extension(ext)
            if conv:
                return conv

        # 4. MIME type fallback
        mime_type, _ = mimetypes.guess_type(source)
        if mime_type:
            conv = converters.get_by_mimetype(mime_type)
            if conv:
                return conv

        raise ValueError(
            f"No converter found for '{source}' (extension: {ext or 'none'}). "
            f"Use --type to specify the format."
        )

    def list_supported(self) -> list[dict]:
        """List all registered converters and their supported formats."""
        result = []
        for conv in converters.list_converters():
            result.append({
                "name": conv.name,
                "extensions": conv.supported_extensions,
                "mimetypes": conv.supported_mimetypes,
            })
        return result
