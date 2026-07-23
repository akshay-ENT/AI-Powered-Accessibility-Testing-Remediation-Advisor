"""Builds a developer-ready, severity-ranked Markdown remediation report."""
from __future__ import annotations

from collections import Counter
from pathlib import Path

from ..models.schemas import ScanRun, Severity
from .snippets import get_fix_snippet

_SEVERITY_ORDER = [Severity.CRITICAL, Severity.SERIOUS, Severity.MODERATE, Severity.MINOR]
_SEVERITY_EMOJI = {
    Severity.CRITICAL: "\U0001F534",
    Severity.SERIOUS: "\U0001F7E0",
    Severity.MODERATE: "\U0001F7E1",
    Severity.MINOR: "\U0001F535",
}


def generate_markdown_report(run: ScanRun, out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    lines: list[str] = []
    lines.append(f"# Accessibility Remediation Report — {run.label}")
    lines.append("")
    lines.append(f"- **Base URL:** {run.base_url}")
    lines.append(f"- **Run ID:** {run.run_id}")
    lines.append(f"- **Started:** {run.started_at.isoformat()}")
    lines.append(f"- **Pages scanned:** {len(run.pages)}")
    lines.append(f"- **Overall accessibility score:** {run.overall_score}/100")
    lines.append("")

    counts = Counter(v.severity for p in run.pages for v in p.violations)
    lines.append("## Violation Summary")
    lines.append("")
    lines.append("| Severity | Count |")
    lines.append("|---|---|")
    for sev in _SEVERITY_ORDER:
        lines.append(f"| {_SEVERITY_EMOJI[sev]} {sev.value.title()} | {counts.get(sev, 0)} |")
    lines.append("")

    for page_result in run.pages:
        if not page_result.violations:
            continue
        lines.append(f"## {page_result.url}")
        lines.append("")
        ranked = sorted(page_result.violations, key=lambda v: _SEVERITY_ORDER.index(v.severity))
        for v in ranked:
            lines.append(f"### {_SEVERITY_EMOJI[v.severity]} [{v.severity.value.upper()}] {v.rule_id} ({v.source.value})")
            lines.append("")
            lines.append(v.description)
            if v.wcag_criteria:
                lines.append("")
                lines.append(f"**WCAG:** {', '.join(v.wcag_criteria)}")
            if v.selector:
                lines.append("")
                lines.append(f"**Selector:** `{v.selector}`")
            if v.html_snippet:
                lines.append("")
                lines.append("**Offending markup:**")
                lines.append("```html")
                lines.append(v.html_snippet)
                lines.append("```")
            fix = v.suggested_fix or get_fix_snippet(v.rule_id)
            if fix:
                lines.append("")
                lines.append("**Suggested fix:**")
                lines.append("```html")
                lines.append(fix)
                lines.append("```")
            if v.help_url:
                lines.append("")
                lines.append(f"[Learn more]({v.help_url})")
            lines.append("")

    report_path = out_dir / f"{run.run_id}.md"
    report_path.write_text("\n".join(lines), encoding="utf-8")
    return report_path
