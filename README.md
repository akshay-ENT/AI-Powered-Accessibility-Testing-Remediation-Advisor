# AI-Powered Accessibility Testing & Remediation Advisor

An agentic accessibility testing tool that:

1. **Crawls** a demo web app with a Playwright-driven crawler agent.
2. Runs **axe-core** WCAG 2.1/2.2 automated scans on every discovered page.
3. Feeds a screenshot of each page to a **local multimodal LLM** (via [Ollama](https://ollama.com), e.g. LLaVA) to catch visual issues axe-core misses — color contrast, semantic/visual structure, and elements that look interactive but may be keyboard traps.
4. Generates a **severity-ranked remediation report** with copy-paste HTML/CSS fix snippets.
5. Tracks scores over time in a **Streamlit trend dashboard** (baseline vs. post-fix runs).
6. Exposes the whole pipeline as a **LangChain tool-calling agent** so it can be driven with natural-language instructions.

## Project structure

```
accessibility_advisor/
├── config.py                 # Settings (Ollama host/models, data dirs) via pydantic-settings
├── main.py                    # CLI entry point (audit / agent commands)
├── models/schemas.py          # Violation, PageResult, ScanRun pydantic models
├── crawler/site_crawler.py    # Playwright BFS crawler (same-origin pages)
├── scanning/                  # axe-core injection + result mapping
├── vision/                    # Screenshot capture + multimodal LLM review (Ollama)
├── remediation/               # Fix-snippet templates + Markdown report generator
├── scoring/score_tracker.py   # Score computation + run-history persistence
├── agent/                     # Deterministic pipeline, LangChain tool, tool-calling agent
└── dashboard/app.py           # Streamlit trend dashboard

demo_app/                      # Small Flask app with seeded WCAG violations to test against
tests/                         # Pytest unit tests (scoring, report generation, schemas)
data/                          # Auto-created at runtime: runs/, reports/, screenshots/
assets/                        # Auto-created at runtime: cached axe-core script
```

## Prerequisites

- Python 3.10+
- [Ollama](https://ollama.com) installed and running locally
- A pulled multimodal Ollama model, e.g.:
  ```powershell
  ollama pull llava
  ollama pull llama3.1
  ```
  (`llava` powers the visual review, `llama3.1` powers the optional chat-style agent — both configurable in `.env`.)

## Setup

```powershell
# 1. Create and activate a virtual environment
python -m venv .venv
.venv\Scripts\Activate.ps1

# 2. Install dependencies
pip install -r requirements.txt

# 3. Install Playwright's bundled browser
playwright install chromium

# 4. Copy environment config
copy .env.example .env
```

## Run the demo app (target for the audit)

```powershell
python demo_app/app.py
```

This starts a small Flask site at `http://localhost:5000` with intentionally seeded accessibility issues (missing `alt` text, missing form labels, low color contrast, skipped heading levels, duplicate IDs, `div`/`span` "buttons" with no keyboard support) spread across four pages.

## Run a baseline audit

In a second terminal (with the venv activated):

```powershell
python -m accessibility_advisor.main audit http://localhost:5000 --label baseline
```

This will:
- Crawl all same-origin pages from the base URL
- Run an axe-core scan + capture a full-page screenshot on each page
- Send each screenshot to the local multimodal LLM for a visual review
- Score the run, save it to `data/runs/`, and write a Markdown report to `data/reports/<run_id>.md`

Use `--no-vision` to skip the LLM step (axe-core only, faster/no Ollama dependency) and `--max-pages` to cap crawl size.

## Make fixes, then run a post-fix audit

Edit `demo_app/templates/*.html` / `demo_app/static/style.css` to fix issues (add `alt` text, labels, increase contrast, etc.), restart the demo app, then run:

```powershell
python -m accessibility_advisor.main audit http://localhost:5000 --label post-fix
```

## View the trend dashboard

```powershell
streamlit run accessibility_advisor/dashboard/app.py
```

Shows the score trend line, a run history table, and a baseline-vs-latest comparison, plus the full remediation report for any selected run.

## Talk to the LangChain agent

Instead of the direct `audit` command, you can drive the same pipeline conversationally (requires an Ollama model that supports tool calling, e.g. `llama3.1`):

```powershell
python -m accessibility_advisor.main agent "Audit http://localhost:5000 and tell me the top issues"
```

## Run the tests

```powershell
pytest
```

Tests cover scoring math, Markdown report generation, and model validation — they don't require Playwright, Ollama, or a running demo app.

## Configuration

All settings live in `.env` (see `.env.example`):

| Variable | Default | Purpose |
|---|---|---|
| `OLLAMA_HOST` | `http://localhost:11434` | Ollama server URL |
| `OLLAMA_VISION_MODEL` | `llava` | Multimodal model for screenshot review |
| `OLLAMA_TEXT_MODEL` | `llama3.1` | Text model for the LangChain agent |
| `MAX_PAGES_PER_CRAWL` | `15` | Crawl safety cap |

## How this maps to the deliverables

- **Crawler agent scanning all pages + axe-core checks** → `accessibility_advisor/crawler/`, `accessibility_advisor/scanning/`
- **Multimodal LLM layer reviewing screenshots** → `accessibility_advisor/vision/`
- **Remediation report with severity-ranked violations + fix snippets** → `accessibility_advisor/remediation/`
- **Accessibility score trend dashboard (baseline vs. post-fix)** → `accessibility_advisor/scoring/`, `accessibility_advisor/dashboard/`
- **LangChain Agents** → `accessibility_advisor/agent/` (deterministic pipeline exposed as a tool-calling agent)
