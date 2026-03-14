"""YAML to Markdown converter."""

from __future__ import annotations

from . import register
from .base import BaseConverter
from ..utils import clean_markdown, read_text_file

try:
    import yaml

    HAS_YAML = True
except ImportError:
    HAS_YAML = False


class YamlConverter(BaseConverter):
    name = "yaml"
    supported_extensions = [".yaml", ".yml"]
    supported_mimetypes = ["application/x-yaml", "text/yaml"]

    def convert(self, source: str, **options) -> str:
        text = read_text_file(source)

        if HAS_YAML:
            try:
                data = yaml.safe_load(text)
                pretty = yaml.dump(data, default_flow_style=False, allow_unicode=True, sort_keys=False)
                md = f"```yaml\n{pretty.strip()}\n```\n"
                return clean_markdown(md)
            except yaml.YAMLError:
                pass

        # Fallback: raw content in fenced block
        md = f"```yaml\n{text.strip()}\n```\n"
        return clean_markdown(md)


if HAS_YAML:
    register(YamlConverter())
