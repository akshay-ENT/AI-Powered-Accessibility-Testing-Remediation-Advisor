"""Pydantic data models shared across the accessibility advisor pipeline."""
from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class Severity(str, Enum):
    CRITICAL = "critical"
    SERIOUS = "serious"
    MODERATE = "moderate"
    MINOR = "minor"


class Source(str, Enum):
    AXE_CORE = "axe-core"
    VISION_LLM = "vision-llm"


class Violation(BaseModel):
    rule_id: str
    description: str
    help_text: str = ""
    help_url: str = ""
    severity: Severity
    source: Source
    selector: Optional[str] = None
    html_snippet: Optional[str] = None
    wcag_criteria: list[str] = Field(default_factory=list)
    suggested_fix: Optional[str] = None


class PageResult(BaseModel):
    url: str
    screenshot_path: Optional[str] = None
    violations: list[Violation] = Field(default_factory=list)


class ScanRun(BaseModel):
    run_id: str
    label: str
    base_url: str
    started_at: datetime
    finished_at: Optional[datetime] = None
    pages: list[PageResult] = Field(default_factory=list)
    overall_score: float = 100.0
