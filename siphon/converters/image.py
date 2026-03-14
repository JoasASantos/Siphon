"""Image to Markdown converter via OCR (Tesseract)."""

from __future__ import annotations

from . import register
from .base import BaseConverter
from ..utils import clean_markdown

try:
    import pytesseract
    from PIL import Image

    HAS_OCR = True
except ImportError:
    HAS_OCR = False


class ImageConverter(BaseConverter):
    name = "image"
    supported_extensions = [".png", ".jpg", ".jpeg", ".gif", ".tiff", ".bmp", ".webp"]
    supported_mimetypes = [
        "image/png",
        "image/jpeg",
        "image/gif",
        "image/tiff",
        "image/bmp",
        "image/webp",
    ]

    def convert(self, source: str, **options) -> str:
        if not HAS_OCR:
            raise ImportError(
                "Image OCR requires pytesseract and Pillow. "
                "Install with: pip install siphon-md[ocr]\n"
                "Also ensure Tesseract is installed on your system."
            )

        img = Image.open(source)
        text = pytesseract.image_to_string(img)

        if not text.strip():
            return "_No text detected in image._\n"

        from pathlib import Path

        filename = Path(source).name
        md = f"# OCR: {filename}\n\n{text.strip()}\n"
        return clean_markdown(md)


if HAS_OCR:
    register(ImageConverter())
