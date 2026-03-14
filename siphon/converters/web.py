"""Web page (URL) to Markdown converter using Playwright."""

from __future__ import annotations

import urllib.request
import urllib.error

from . import register
from .base import BaseConverter
from ..utils import clean_markdown

try:
    from playwright.sync_api import sync_playwright

    HAS_PLAYWRIGHT = True
except ImportError:
    HAS_PLAYWRIGHT = False


class WebConverter(BaseConverter):
    name = "web"
    # Special virtual extension for URL routing
    supported_extensions = [".url"]
    supported_mimetypes = []

    def convert(self, source: str, **options) -> str:
        js_enabled = options.get("js", True)
        timeout = options.get("timeout", 30) * 1000  # ms
        headers = options.get("headers", {})

        if js_enabled and HAS_PLAYWRIGHT:
            html = self._fetch_with_playwright(source, timeout, headers)
        else:
            html = self._fetch_simple(source, headers, options.get("timeout", 30))

        # Convert HTML to Markdown using the HTML converter's shared function
        from .html import html_to_markdown

        return html_to_markdown(html, **options)

    def _fetch_with_playwright(self, url: str, timeout: int, headers: dict) -> str:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(
                user_agent=(
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/120.0.0.0 Safari/537.36"
                ),
                extra_http_headers=headers if headers else {},
            )
            page = context.new_page()
            try:
                page.goto(url, wait_until="networkidle", timeout=timeout)
                # Give dynamic content a moment to settle
                page.wait_for_timeout(1000)
                html = page.content()
            finally:
                context.close()
                browser.close()
        return html

    def _fetch_simple(self, url: str, headers: dict, timeout: int) -> str:
        req = urllib.request.Request(url)
        req.add_header(
            "User-Agent",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36",
        )
        for k, v in (headers or {}).items():
            req.add_header(k, v)

        with urllib.request.urlopen(req, timeout=timeout) as resp:
            charset = resp.headers.get_content_charset() or "utf-8"
            return resp.read().decode(charset, errors="replace")


register(WebConverter())
