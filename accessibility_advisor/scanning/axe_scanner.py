"""Runs axe-core against a loaded Playwright page and maps results to our schema."""
from __future__ import annotations

from playwright.sync_api import Page

from ..models.schemas import Severity, Source, Violation
from .axe_assets import ensure_axe_core

_IMPACT_MAP = {
    "critical": Severity.CRITICAL,
    "serious": Severity.SERIOUS,
    "moderate": Severity.MODERATE,
    "minor": Severity.MINOR,
}


def run_axe_scan(page: Page) -> list[Violation]:
    """Injects axe-core into the current page and runs a full accessibility scan."""
    axe_path = ensure_axe_core()
    page.add_script_tag(path=str(axe_path))
    raw = page.evaluate("async () => await axe.run()")

    violations: list[Violation] = []
    for item in raw.get("violations", []):
        severity = _IMPACT_MAP.get(item.get("impact"), Severity.MODERATE)
        wcag_tags = [tag for tag in item.get("tags", []) if tag.startswith("wcag")]
        nodes = item.get("nodes") or [{}]
        for node in nodes:
            target = node.get("target") or []
            violations.append(
                Violation(
                    rule_id=item.get("id", "unknown-rule"),
                    description=item.get("description", ""),
                    help_text=item.get("help", ""),
                    help_url=item.get("helpUrl", ""),
                    severity=severity,
                    source=Source.AXE_CORE,
                    selector=", ".join(target) if target else None,
                    html_snippet=node.get("html"),
                    wcag_criteria=wcag_tags,
                )
            )
    return violations
