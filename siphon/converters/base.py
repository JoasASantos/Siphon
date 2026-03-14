"""Base converter interface for all Siphon converters."""

from abc import ABC, abstractmethod


class BaseConverter(ABC):
    """Abstract base class for all content-to-Markdown converters."""

    name: str = "base"
    supported_extensions: list[str] = []
    supported_mimetypes: list[str] = []

    @abstractmethod
    def convert(self, source: str, **options) -> str:
        """Convert source to Markdown.

        Args:
            source: File path or URL to convert.
            **options: Converter-specific options.

        Returns:
            Markdown string.
        """

    def accepts(self, extension: str) -> bool:
        return extension.lower() in self.supported_extensions
