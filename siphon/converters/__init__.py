"""Converter registry — auto-discovers and registers all available converters."""

from __future__ import annotations

from .base import BaseConverter

_registry: dict[str, BaseConverter] = {}
_mime_registry: dict[str, BaseConverter] = {}


def register(converter: BaseConverter) -> None:
    """Register a converter for its supported extensions and MIME types."""
    for ext in converter.supported_extensions:
        _registry[ext.lower()] = converter
    for mime in converter.supported_mimetypes:
        _mime_registry[mime.lower()] = converter


def get_by_extension(ext: str) -> BaseConverter | None:
    return _registry.get(ext.lower())


def get_by_mimetype(mime: str) -> BaseConverter | None:
    return _mime_registry.get(mime.lower())


def get_by_name(name: str) -> BaseConverter | None:
    for conv in _registry.values():
        if conv.name == name:
            return conv
    return None


def list_converters() -> list[BaseConverter]:
    seen = set()
    result = []
    for conv in _registry.values():
        if id(conv) not in seen:
            seen.add(id(conv))
            result.append(conv)
    return result


def _load_all() -> None:
    """Import all converter modules to trigger registration."""
    import importlib

    modules = [
        "siphon.converters.html",
        "siphon.converters.csv_conv",
        "siphon.converters.json_conv",
        "siphon.converters.xml_conv",
        "siphon.converters.yaml_conv",
        "siphon.converters.web",
        "siphon.converters.pdf",
        "siphon.converters.docx_conv",
        "siphon.converters.xlsx_conv",
        "siphon.converters.pptx_conv",
        "siphon.converters.epub_conv",
        "siphon.converters.image",
    ]
    for mod_name in modules:
        try:
            importlib.import_module(mod_name)
        except ImportError:
            pass  # Optional dependency not installed


_load_all()
