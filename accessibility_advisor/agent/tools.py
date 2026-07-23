"""LangChain tools exposing the audit pipeline to an agent."""
from __future__ import annotations

from collections import Counter

from langchain_core.tools import tool

from ..models.schemas import Severity
from .pipeline import run_full_audit

_SEVERITY_ORDER = {Severity.CRITICAL: 0, Severity.SERIOUS: 1, Severity.MODERATE: 2, Severity.MINOR: 3}


@tool
def audit_website(base_url: str, label: str = "agent-run", max_pages: int = 10) -> str:
    """Crawl the given website, run axe-core + multimodal LLM accessibility scans on every
    discovered page, generate a remediation report, and return a summary including the
    overall accessibility score, the top violated rules (with counts and severity), and
    where the full report was saved."""
    run = run_full_audit(base_url=base_url, label=label, max_pages=max_pages)
    all_violations = [v for p in run.pages for v in p.violations]
    total_violations = len(all_violations)

    counts = Counter((v.rule_id, v.severity, v.description) for v in all_violations)
    top_rules = sorted(
        counts.items(),
        key=lambda item: (_SEVERITY_ORDER[item[0][1]], -item[1]),
    )[:5]

    top_rules_lines = "\n".join(
        f"- [{severity.value.upper()}] {rule_id} (x{count}): {description}"
        for (rule_id, severity, description), count in top_rules
    )

    return (
        f"Audited {len(run.pages)} pages at {base_url}. "
        f"Overall accessibility score: {run.overall_score}/100. "
        f"Found {total_violations} violations. Run ID: {run.run_id}. "
        f"Report saved under data/reports/{run.run_id}.md\n\n"
        f"Top violated rules (most severe first):\n{top_rules_lines}"
    )
