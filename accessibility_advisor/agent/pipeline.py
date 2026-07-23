"""End-to-end audit pipeline: crawl -> axe-core scan -> screenshot -> vision LLM review ->
score -> remediation report. This is the deterministic core used both directly (CLI `audit`
command) and as a tool by the LangChain agent."""
from __future__ import annotations

import uuid
from datetime import datetime

from playwright.sync_api import sync_playwright

from ..config import settings
from ..crawler.site_crawler import SiteCrawler
from ..models.schemas import PageResult, ScanRun
from ..remediation.report_generator import generate_markdown_report
from ..scanning.axe_scanner import run_axe_scan
from ..scoring.score_tracker import compute_overall_score, save_run
from ..vision.screenshot_capture import capture_full_page_screenshot
from ..vision.vision_reviewer import review_screenshot


def run_full_audit(base_url: str, label: str = "run", max_pages: int = 15, use_vision: bool = True) -> ScanRun:
    run_id = f"{datetime.now().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:6]}"
    run = ScanRun(run_id=run_id, label=label, base_url=base_url, started_at=datetime.now())

    crawler = SiteCrawler(base_url=base_url, max_pages=max_pages)
    urls = crawler.discover_pages()

    screenshots_dir = settings.data_dir / "screenshots" / run_id

    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page()
        for index, url in enumerate(urls):
            try:
                page.goto(url, wait_until="networkidle", timeout=15000)
            except Exception:
                continue

            violations = run_axe_scan(page)
            screenshot_path = capture_full_page_screenshot(page, screenshots_dir, f"page-{index}")

            if use_vision:
                try:
                    violations += review_screenshot(screenshot_path)
                except Exception as exc:  # local LLM may be unavailable/unreachable
                    print(f"[vision] skipped for {url}: {exc}")

            run.pages.append(PageResult(url=url, screenshot_path=str(screenshot_path), violations=violations))
        browser.close()

    run.finished_at = datetime.now()
    run.overall_score = compute_overall_score(run)

    save_run(run, settings.data_dir / "runs")
    generate_markdown_report(run, settings.data_dir / "reports")
    return run
