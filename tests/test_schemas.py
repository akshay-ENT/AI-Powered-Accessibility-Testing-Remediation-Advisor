from __future__ import annotations

from datetime import datetime

import pytest

from accessibility_advisor.models.schemas import PageResult, ScanRun, Severity, Source, Violation


def test_violation_requires_severity_and_source():
    v = Violation(rule_id="color-contrast", description="low contrast", severity=Severity.SERIOUS, source=Source.AXE_CORE)
    assert v.severity == Severity.SERIOUS
    assert v.source == Source.AXE_CORE
    assert v.wcag_criteria == []


def test_severity_rejects_invalid_value():
    with pytest.raises(ValueError):
        Severity("catastrophic")


def test_page_result_defaults_to_no_violations():
    page = PageResult(url="https://example.com")
    assert page.violations == []


def test_scan_run_accumulates_pages():
    run = ScanRun(run_id="r1", label="baseline", base_url="https://example.com", started_at=datetime.now())
    run.pages.append(PageResult(url="https://example.com/"))
    assert len(run.pages) == 1
    assert run.overall_score == 100.0
