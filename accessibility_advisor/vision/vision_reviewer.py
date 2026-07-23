"""Uses a local multimodal LLM (via Ollama) to catch visual a11y issues axe-core misses."""
from __future__ import annotations

import base64
import json
from pathlib import Path

import ollama

from ..config import settings
from ..models.schemas import Severity, Source, Violation

_PROMPT = """You are an expert web accessibility auditor following WCAG 2.1/2.2 guidelines.
Examine the attached screenshot of a rendered web page and identify visual accessibility issues
that automated rule-based scanners (like axe-core) typically MISS, such as:
- Insufficient color contrast between text and background
- Poor semantic/visual structure (e.g. headings that look like body text, or vice versa)
- Elements that visually look interactive (buttons/links) but may not be reachable or operable by keyboard
- Missing or unclear focus indicators
- Content that relies solely on color to convey meaning
- Text that is too small, crowded, or low-contrast to read comfortably

Respond ONLY with a JSON array (no prose, no markdown fences). Each item must have the keys:
"issue" (short title), "description" (what you see and why it's a problem),
"severity" (one of: critical, serious, moderate, minor),
"wcag_criteria" (list of WCAG success criteria numbers, e.g. ["1.4.3", "2.4.7"]),
"suggested_fix" (a concrete HTML/CSS code suggestion that fixes it).
If you find no issues, respond with exactly: []
"""

_client = ollama.Client(host=settings.ollama_host)


def _image_to_b64(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode("utf-8")


def review_screenshot(screenshot_path: Path) -> list[Violation]:
    """Sends a page screenshot to the local multimodal LLM and returns extra violations."""
    response = _client.chat(
        model=settings.ollama_vision_model,
        messages=[
            {
                "role": "user",
                "content": _PROMPT,
                "images": [_image_to_b64(screenshot_path)],
            }
        ],
        options={"temperature": 0.1},
    )
    content = response["message"]["content"].strip()
    findings = _safe_parse_json(content)

    violations: list[Violation] = []
    for finding in findings:
        if not isinstance(finding, dict):
            continue
        try:
            severity = Severity(str(finding.get("severity", "moderate")).lower())
        except ValueError:
            severity = Severity.MODERATE

        issue_title = finding.get("issue", "visual-issue")
        slug = "".join(c if c.isalnum() else "-" for c in issue_title.lower()).strip("-")[:40]
        violations.append(
            Violation(
                rule_id=f"llm-visual-{slug or 'issue'}",
                description=finding.get("description", issue_title),
                help_text=issue_title,
                severity=severity,
                source=Source.VISION_LLM,
                wcag_criteria=finding.get("wcag_criteria", []) or [],
                suggested_fix=finding.get("suggested_fix"),
            )
        )
    return violations


def _safe_parse_json(content: str) -> list:
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        start, end = content.find("["), content.rfind("]")
        if start != -1 and end != -1 and end > start:
            try:
                return json.loads(content[start : end + 1])
            except json.JSONDecodeError:
                return []
        return []
