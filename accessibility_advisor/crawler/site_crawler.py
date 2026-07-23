"""Breadth-first crawler that discovers same-origin pages of a demo web app."""
from __future__ import annotations

from urllib.parse import urlparse

from playwright.sync_api import sync_playwright


class SiteCrawler:
    """Discovers internal pages of a web app starting from a base URL."""

    def __init__(self, base_url: str, max_pages: int = 15, max_depth: int = 3):
        self.base_url = base_url.rstrip("/")
        self.max_pages = max_pages
        self.max_depth = max_depth
        self._domain = urlparse(self.base_url).netloc

    def _is_internal(self, url: str) -> bool:
        netloc = urlparse(url).netloc
        return netloc in ("", self._domain)

    @staticmethod
    def _normalize(url: str) -> str:
        return url.split("#")[0].rstrip("/")

    def discover_pages(self) -> list[str]:
        """Crawl the site and return a list of discovered internal page URLs."""
        visited: set[str] = set()
        queue: list[tuple[str, int]] = [(self.base_url, 0)]
        discovered: list[str] = []

        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            page = browser.new_page()
            while queue and len(discovered) < self.max_pages:
                url, depth = queue.pop(0)
                norm = self._normalize(url)
                if norm in visited or depth > self.max_depth:
                    continue
                visited.add(norm)
                try:
                    page.goto(url, wait_until="networkidle", timeout=15000)
                except Exception:
                    continue
                discovered.append(url)
                if depth < self.max_depth:
                    hrefs = page.eval_on_selector_all("a[href]", "els => els.map(e => e.href)")
                    for href in hrefs:
                        if self._is_internal(href) and self._normalize(href) not in visited:
                            queue.append((href, depth + 1))
            browser.close()
        return discovered
