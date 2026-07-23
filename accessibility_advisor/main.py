"""CLI entry point.

Usage:
    python -m accessibility_advisor.main audit http://localhost:5000 --label baseline
    python -m accessibility_advisor.main agent "audit http://localhost:5000"
"""
from __future__ import annotations

import argparse

from .agent.langchain_agent import run_agent
from .agent.pipeline import run_full_audit


def main() -> None:
    parser = argparse.ArgumentParser(description="AI-Powered Accessibility Testing & Remediation Advisor")
    subparsers = parser.add_subparsers(dest="command", required=True)

    audit_parser = subparsers.add_parser("audit", help="Run a full crawl + axe-core + vision LLM audit")
    audit_parser.add_argument("url", help="Base URL of the web app to audit")
    audit_parser.add_argument("--label", default="baseline", help="Label for this run, e.g. baseline or post-fix")
    audit_parser.add_argument("--max-pages", type=int, default=15)
    audit_parser.add_argument("--no-vision", action="store_true", help="Skip the multimodal LLM visual review")

    agent_parser = subparsers.add_parser("agent", help="Talk to the LangChain accessibility agent")
    agent_parser.add_argument("instruction", help="Natural language instruction, e.g. 'audit http://localhost:5000'")

    args = parser.parse_args()

    if args.command == "audit":
        run = run_full_audit(
            base_url=args.url,
            label=args.label,
            max_pages=args.max_pages,
            use_vision=not args.no_vision,
        )
        total_violations = sum(len(p.violations) for p in run.pages)
        print(f"Run {run.run_id} complete — {len(run.pages)} pages scanned, {total_violations} violations found.")
        print(f"Overall accessibility score: {run.overall_score}/100")
        print(f"Report: data/reports/{run.run_id}.md")
    elif args.command == "agent":
        print(run_agent(args.instruction))


if __name__ == "__main__":
    main()
