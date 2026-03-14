"""Siphon CLI — command-line interface."""

from __future__ import annotations

import sys
from pathlib import Path

import click
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

from . import __version__
from .core import SiphonEngine

console = Console(stderr=True)
output_console = Console()

BANNER = r"""
  _____ _       _
 / ____(_)     | |
| (___  _ _ __ | |__   ___  _ __
 \___ \| | '_ \| '_ \ / _ \| '_ \
 ____) | | |_) | | | | (_) | | | |
|_____/|_| .__/|_| |_|\___/|_| |_|
         | |
         |_|
"""


@click.command(context_settings={"help_option_names": ["-h", "--help"]})
@click.argument("source")
@click.option("-o", "--output", type=click.Path(), default=None, help="Output file path (default: stdout).")
@click.option("-t", "--type", "force_type", default=None, help="Force input type (pdf, docx, html, csv, web, etc.).")
@click.option("--js/--no-js", default=True, help="Enable/disable JavaScript rendering for web pages.")
@click.option("--headers", default=None, help="Custom HTTP headers as JSON string.")
@click.option("--timeout", default=30, type=int, help="Web page load timeout in seconds.")
@click.option("--clean", is_flag=True, default=False, help="Strip images and links (text-only markdown).")
@click.option("--list-formats", is_flag=True, default=False, help="List all supported formats and exit.")
@click.version_option(version=__version__, prog_name="siphon")
def main(
    source: str,
    output: str | None,
    force_type: str | None,
    js: bool,
    headers: str | None,
    timeout: int,
    clean: bool,
    list_formats: bool,
) -> None:
    """Siphon — Extract. Convert. Distill.

    Universal content-to-Markdown converter. Pass a URL or file path as SOURCE.

    \b
    Examples:
      siphon https://example.com
      siphon document.pdf -o output.md
      siphon data.csv
      siphon page.html --clean
      siphon https://spa-site.com --timeout 60
      siphon https://simple-page.com --no-js
    """
    if list_formats:
        _show_formats()
        return

    engine = SiphonEngine()

    # Build options dict
    options: dict = {
        "js": js,
        "timeout": timeout,
        "clean": clean,
    }
    if headers:
        import json

        try:
            options["headers"] = json.loads(headers)
        except json.JSONDecodeError:
            console.print("[red]Error:[/red] --headers must be a valid JSON string.")
            sys.exit(1)

    try:
        console.print(
            f"[bold cyan]Siphon[/bold cyan] [dim]v{__version__}[/dim] — converting [yellow]{source}[/yellow]..."
        )
        result = engine.convert(source, force_type=force_type, **options)

        if clean:
            result = _strip_md_media(result)

        if output:
            Path(output).write_text(result, encoding="utf-8")
            console.print(f"[green]Done![/green] Saved to [bold]{output}[/bold]")
        else:
            click.echo(result)

    except FileNotFoundError as e:
        console.print(f"[red]Error:[/red] {e}")
        sys.exit(1)
    except ValueError as e:
        console.print(f"[red]Error:[/red] {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        console.print("\n[yellow]Aborted.[/yellow]")
        sys.exit(130)
    except Exception as e:
        console.print(f"[red]Error:[/red] {e}")
        sys.exit(1)


def _show_formats() -> None:
    """Display all registered converters."""
    engine = SiphonEngine()
    formats = engine.list_supported()
    console.print(Panel(Text("Siphon — Supported Formats", style="bold cyan"), expand=False))
    for fmt in formats:
        exts = ", ".join(fmt["extensions"]) or "n/a"
        console.print(f"  [bold]{fmt['name']:12s}[/bold] → {exts}")


def _strip_md_media(md: str) -> str:
    """Remove images and links from markdown, keeping link text."""
    import re

    # Remove images: ![alt](url) → alt
    md = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", md)
    # Simplify links: [text](url) → text
    md = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", md)
    return md
