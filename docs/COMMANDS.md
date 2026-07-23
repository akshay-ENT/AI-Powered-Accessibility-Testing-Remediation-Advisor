# Commands Reference

All commands assume PowerShell on Windows, run from the project root:
`C:\Users\akshay.patel\Documents\AI-Powered-Accessibility-Testing-Remediation-Advisor`

## 1. One-time setup

```powershell
# Create and activate the virtual environment
python -m venv .venv
& .\.venv\Scripts\Activate.ps1

# Install Python dependencies
pip install -r requirements.txt

# On a corporate network with an SSL-intercepting proxy, also install:
pip install pip-system-certs

# Install the Playwright Chromium browser
python -m playwright install chromium
```

### Install Ollama (local LLM runtime)

```powershell
winget install --id Ollama.Ollama --source winget --accept-package-agreements --accept-source-agreements
```

### Pull the required models

```powershell
ollama pull llava        # multimodal vision model — reviews screenshots
ollama pull llama3.1      # text/tool-calling model — powers the LangChain agent
```

Ollama serves models locally at **http://localhost:11434** (configurable via `OLLAMA_HOST` in `.env`).

## 2. Run the demo target app

The seeded demo Flask app is what the advisor audits by default in this project.

```powershell
& .\.venv\Scripts\Activate.ps1
python demo_app\app.py
```

Serves at **http://localhost:5000**. Leave this running in its own terminal while you run audits against it.

## 3. Run an audit (CLI)

```powershell
& .\.venv\Scripts\Activate.ps1

# Full audit (axe-core + vision LLM) — takes ~10-15 min for a few pages on CPU
python -m accessibility_advisor.main audit http://localhost:5000 --label baseline

# After making fixes, run again with a different label to compare
python -m accessibility_advisor.main audit http://localhost:5000 --label post-fix

# Optional flags
python -m accessibility_advisor.main audit http://localhost:5000 --label baseline --max-pages 5
python -m accessibility_advisor.main audit http://localhost:5000 --label baseline --no-vision   # skip the vision LLM step (much faster)
```

Output includes the run ID, pages scanned, violation count, overall score, and the path to the generated report (`data/reports/<run_id>.md`).

## 4. Run the trend dashboard

```powershell
& .\.venv\Scripts\Activate.ps1
streamlit run accessibility_advisor\dashboard\app.py
```

Opens at **http://localhost:8501**. Shows score-over-time, run history, a baseline-vs-any-label comparison table, and an embedded viewer for any run's full Markdown report.

## 5. Talk to the LangChain agent

```powershell
& .\.venv\Scripts\Activate.ps1
python -m accessibility_advisor.main agent "Audit http://localhost:5000 and tell me the top 3 accessibility issues"
```

The agent (`llama3.1` via `create_agent`) decides to call the `audit_website` tool, which runs the same full pipeline as the `audit` CLI command, then summarizes the results in natural language.

## 6. Run the test suite

```powershell
& .\.venv\Scripts\Activate.ps1
pytest
```

## 7. Useful diagnostics

```powershell
ollama list                 # models pulled locally
ollama ps                   # models currently loaded / active
Get-Process ollama          # check the Ollama server process
```

## Quick reference table

| Purpose | Command | URL |
|---|---|---|
| Start demo app | `python demo_app\app.py` | http://localhost:5000 |
| Run baseline audit | `python -m accessibility_advisor.main audit http://localhost:5000 --label baseline` | — |
| Run post-fix audit | `python -m accessibility_advisor.main audit http://localhost:5000 --label post-fix` | — |
| View dashboard | `streamlit run accessibility_advisor\dashboard\app.py` | http://localhost:8501 |
| Ask the agent | `python -m accessibility_advisor.main agent "<instruction>"` | — |
| Ollama server | (started automatically by the Ollama service) | http://localhost:11434 |
