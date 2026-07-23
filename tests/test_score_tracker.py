from __future__ import annotations

from accessibility_advisor.models.schemas import PageResult, ScanRun, Severity, Source, Violation
from accessibility_advisor.scoring.score_tracker import compute_overall_score, compute_page_score
from datetime import datetime


def _violation(severity: Severity) -> Violation:
    return Violation(
        rule_id="test-rule",
        description="test",
        severity=severity,
        source=Source.AXE_CORE,
    )


def test_compute_page_score_no_violations():
    page = PageResult(url="https://example.com")
    assert compute_page_score(page) == 100.0


def test_compute_page_score_applies_severity_weights():
    page = PageResult(url="https://example.com", violations=[_violation(Severity.CRITICAL), _violation(Severity.MINOR)])
    # 100 - (10 + 1) = 89
    assert compute_page_score(page) == 89.0


def test_compute_page_score_never_negative():
    page = PageResult(url="https://example.com", violations=[_violation(Severity.CRITICAL) for _ in range(20)])
    assert compute_page_score(page) == 0.0


def test_compute_overall_score_empty_run():
    run = ScanRun(run_id="r1", label="baseline", base_url="https://example.com", started_at=datetime.now())
    assert compute_overall_score(run) == 100.0


def test_compute_overall_score_averages_pages():
    run = ScanRun(run_id="r1", label="baseline", base_url="https://example.com", started_at=datetime.now())
    run.pages = [
        PageResult(url="https://example.com/a", violations=[_violation(Severity.CRITICAL)]),
        PageResult(url="https://example.com/b", violations=[]),
    ]
    # (90 + 100) / 2 = 95
    assert compute_overall_score(run) == 95.0
