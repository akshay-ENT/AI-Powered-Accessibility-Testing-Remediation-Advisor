from __future__ import annotations

from datetime import datetime

from accessibility_advisor.models.schemas import PageResult, ScanRun, Severity, Source, Violation
from accessibility_advisor.remediation.report_generator import generate_markdown_report


def test_generate_markdown_report_creates_file(tmp_path):
    run = ScanRun(
        run_id="test-run-1",
        label="baseline",
        base_url="https://example.com",
        started_at=datetime.now(),
        overall_score=87.5,
    )
    run.pages = [
        PageResult(
            url="https://example.com/",
            violations=[
                Violation(
                    rule_id="image-alt",
                    description="Images must have alternate text",
                    severity=Severity.CRITICAL,
                    source=Source.AXE_CORE,
                    wcag_criteria=["wcag111"],
                    html_snippet="<img src='hero.jpg'>",
                )
            ],
        )
    ]

    report_path = generate_markdown_report(run, tmp_path)

    assert report_path.exists()
    content = report_path.read_text(encoding="utf-8")
    assert "Accessibility Remediation Report" in content
    assert "image-alt" in content
    assert "87.5" in content
    assert "Suggested fix" in content


def test_generate_markdown_report_skips_pages_without_violations(tmp_path):
    run = ScanRun(
        run_id="test-run-2",
        label="baseline",
        base_url="https://example.com",
        started_at=datetime.now(),
    )
    run.pages = [PageResult(url="https://example.com/clean")]

    report_path = generate_markdown_report(run, tmp_path)
    content = report_path.read_text(encoding="utf-8")

    assert "https://example.com/clean" not in content
