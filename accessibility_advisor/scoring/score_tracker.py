"""Computes accessibility scores and tracks run history for baseline vs. post-fix trends."""
from __future__ import annotations

import json
from pathlib import Path

from ..models.schemas import PageResult, ScanRun, Severity

SEVERITY_WEIGHTS: dict[Severity, float] = {
    Severity.CRITICAL: 10.0,
    Severity.SERIOUS: 5.0,
    Severity.MODERATE: 2.0,
    Severity.MINOR: 1.0,
}


def compute_page_score(page: PageResult) -> float:
    penalty = sum(SEVERITY_WEIGHTS[v.severity] for v in page.violations)
    return max(0.0, round(100.0 - penalty, 2))


def compute_overall_score(run: ScanRun) -> float:
    if not run.pages:
        return 100.0
    return round(sum(compute_page_score(p) for p in run.pages) / len(run.pages), 2)


def save_run(run: ScanRun, runs_dir: Path) -> Path:
    """Persists the full run detail as JSON and appends a summary row to history.json."""
    runs_dir.mkdir(parents=True, exist_ok=True)
    run_path = runs_dir / f"{run.run_id}.json"
    run_path.write_text(run.model_dump_json(indent=2), encoding="utf-8")
    _append_history(run, runs_dir)
    return run_path


def _append_history(run: ScanRun, runs_dir: Path) -> None:
    history_path = runs_dir / "history.json"
    history: list[dict] = []
    if history_path.exists():
        history = json.loads(history_path.read_text(encoding="utf-8"))
    history.append(
        {
            "run_id": run.run_id,
            "label": run.label,
            "base_url": run.base_url,
            "started_at": run.started_at.isoformat(),
            "overall_score": run.overall_score,
            "page_count": len(run.pages),
            "violation_count": sum(len(p.violations) for p in run.pages),
        }
    )
    history_path.write_text(json.dumps(history, indent=2), encoding="utf-8")


def load_history(runs_dir: Path) -> list[dict]:
    history_path = runs_dir / "history.json"
    if not history_path.exists():
        return []
    return json.loads(history_path.read_text(encoding="utf-8"))
