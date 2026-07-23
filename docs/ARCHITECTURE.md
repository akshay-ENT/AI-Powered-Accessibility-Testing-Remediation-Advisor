# Architecture — AI-Powered Accessibility Testing & Remediation Advisor

## 1. Overview

This tool crawls a web application, runs automated WCAG 2.1/2.2 checks with
**axe-core**, layers on a **multimodal LLM visual review** (contrast,
semantic structure, keyboard traps that automated rules miss), scores the
site, and produces a severity-ranked remediation report with copy-paste code
fixes. A **Streamlit dashboard** tracks the score across runs (baseline vs.
post-fix), and a **LangChain agent** exposes the whole pipeline as a
natural-language-driven tool.

## 2. High-level architecture

```mermaid
flowchart TD
    U[User / CLI] -->|audit command| CLI[main.py CLI]
    U -->|natural language| Agent[LangChain agent<br/>create_agent + llama3.1]

    Agent -->|tool call| Tool[audit_website tool]
    Tool --> Pipeline
    CLI --> Pipeline[run_full_audit<br/>pipeline.py]

    Pipeline --> Crawler[SiteCrawler<br/>Playwright BFS crawl]
    Crawler --> PageLoop{For each page}

    PageLoop --> Axe[axe-core scan<br/>axe_scanner.py]
    PageLoop --> Shot[Full-page screenshot<br/>screenshot_capture.py]
    Shot --> Vision[Vision LLM review<br/>llava via Ollama]

    Axe --> Merge[Merge violations]
    Vision --> Merge
    Merge --> Score[Score run<br/>score_tracker.py]
    Score --> Report[Markdown report<br/>report_generator.py]
    Score --> History[(data/runs/history.json)]
    Report --> ReportFile[(data/reports/*.md)]

    History --> Dashboard[Streamlit dashboard<br/>dashboard/app.py]
    ReportFile --> Dashboard
```

## 3. Components

| Component | Path | Responsibility |
|---|---|---|
| CLI entry point | `accessibility_advisor/main.py` | `audit` and `agent` subcommands |
| Config | `accessibility_advisor/config.py` | Pydantic `Settings` (Ollama host/models, paths, page limits) via `.env` |
| Crawler | `accessibility_advisor/crawler/site_crawler.py` | BFS discovery of same-origin pages via Playwright, following `<a href>` links |
| Axe scanner | `accessibility_advisor/scanning/axe_scanner.py`, `axe_assets.py` | Injects cached `axe-core` JS into the page, runs the scan, maps results to `Violation` models |
| Screenshot capture | `accessibility_advisor/vision/screenshot_capture.py` | Full-page PNG screenshot per page, saved under `data/screenshots/<run_id>/` |
| Vision reviewer | `accessibility_advisor/vision/vision_reviewer.py` | Sends the screenshot to a local multimodal LLM (`llava` via Ollama) and parses its findings into `Violation` models (rule id prefixed `llm-visual-*`) |
| Scoring | `accessibility_advisor/scoring/score_tracker.py` | Computes a 0–100 score per run (100 minus severity-weighted penalties, averaged across pages) and persists run history |
| Remediation | `accessibility_advisor/remediation/report_generator.py`, `snippets.py` | Renders a Markdown report grouped by page/severity, with WCAG references and suggested-fix code snippets |
| Pipeline orchestrator | `accessibility_advisor/agent/pipeline.py` | `run_full_audit()` — glues crawler → axe → screenshot → vision → score → report into one deterministic call |
| LangChain tool | `accessibility_advisor/agent/tools.py` | Wraps `run_full_audit()` as the `audit_website` LangChain tool |
| LangChain agent | `accessibility_advisor/agent/langchain_agent.py` | `create_agent()` (LangGraph-based, LangChain 1.x) driving `ChatOllama` (`llama3.1`) with the `audit_website` tool |
| Dashboard | `accessibility_advisor/dashboard/app.py` | Streamlit app: score trend chart, run history table, baseline-vs-label comparison, embedded report viewer |
| Demo target app | `demo_app/` | Small Flask app with intentionally seeded accessibility issues (missing alt text, unlabeled form fields, low contrast, non-semantic nav, duplicate IDs) used to exercise the pipeline |
| Data models | `accessibility_advisor/models/schemas.py` | Pydantic models: `Severity`, `Source`, `Violation`, `PageResult`, `ScanRun` |

## 4. Data flow (per `audit` run)

1. `SiteCrawler.discover_pages()` does a BFS crawl from `base_url`, following real `<a href>` links up to `max_pages`, staying same-origin.
2. For each discovered URL, Playwright navigates to the page and:
   - `run_axe_scan()` injects `axe-core` and returns `Violation` objects (`source=axe-core`).
   - `capture_full_page_screenshot()` saves a PNG under `data/screenshots/<run_id>/page-N.png`.
   - If vision is enabled, `review_screenshot()` sends the PNG to the local `llava` model via Ollama's chat API, asking it to flag contrast, semantic-structure, and keyboard-trap issues; the JSON-ish response is parsed into `Violation` objects (`source=vision-llm`, rule ids prefixed `llm-visual-*`).
3. All violations for a page are combined into a `PageResult`.
4. `compute_overall_score()` scores each page (100 − Σ severity penalties, floored at 0) and averages across pages for `ScanRun.overall_score`.
5. `save_run()` appends a summary row to `data/runs/history.json` and writes the full `ScanRun` to `data/runs/<run_id>.json`.
6. `generate_markdown_report()` writes `data/reports/<run_id>.md`: a severity-sorted, per-page breakdown with WCAG tags, offending markup, and a suggested-fix snippet per violation.

## 5. Scoring model

- Start at **100** per page.
- Subtract per violation based on severity: `CRITICAL=10`, `SERIOUS=5`, `MODERATE=2`, `MINOR=1`.
- Floor each page's score at **0**.
- `ScanRun.overall_score` = average of all page scores.

## 6. Why a deterministic pipeline *and* an agent

`run_full_audit()` is a plain, deterministic Python function — reliable, testable, and fast to run directly from the CLI or dashboard. It is also wrapped as a single LangChain tool (`audit_website`) and handed to a LangGraph-based `create_agent()` so the same capability can be driven conversationally (e.g., *"Audit http://localhost:5000 and tell me the top issues"*). The agent only adds a natural-language layer on top — it does not change or duplicate the underlying scan logic.

## 7. Local LLM stack (Ollama)

- **Text/tool-calling model:** `llama3.1` — powers the LangChain agent's reasoning and tool selection.
- **Vision model:** `llava` — reviews page screenshots for visual accessibility issues axe-core cannot detect (contrast between arbitrary elements, unclear focus indicators, elements that look interactive but aren't, poor visual hierarchy).
- Both run fully locally via [Ollama](https://ollama.com); no data leaves the machine. CPU-only inference is slow (roughly 2–4 minutes per screenshot with `llava`), so a 4-page audit with vision enabled takes ~10–15 minutes.

## 8. Known limitations

- The crawler only follows real `<a href>` links (by design, to mirror how assistive technology and search engines discover pages) — JS-only `onclick` navigation will not be crawled.
- Vision-LLM output is generative and not fully deterministic; violation counts for the same page can vary slightly between runs.
- No authentication/session handling is implemented — the crawler visits pages anonymously.
