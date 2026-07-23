"""Full-page screenshot capture used as input for the multimodal LLM review."""
from __future__ import annotations

from pathlib import Path

from playwright.sync_api import Page


def capture_full_page_screenshot(page: Page, out_dir: Path, name: str) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{name}.png"
    page.screenshot(path=str(path), full_page=True)
    return path
