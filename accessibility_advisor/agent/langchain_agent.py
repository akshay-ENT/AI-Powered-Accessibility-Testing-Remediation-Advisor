"""A LangChain tool-calling agent that can be instructed in natural language to run audits.

Built on LangChain 1.x's `create_agent` (LangGraph-based agent runtime).
"""
from __future__ import annotations

from langchain.agents import create_agent
from langchain_ollama import ChatOllama

from ..config import settings
from .tools import audit_website

SYSTEM_PROMPT = """You are an accessibility engineering assistant. You have a tool that can crawl a
website and run a full WCAG 2.1/2.2 accessibility audit (axe-core + multimodal LLM visual review).
Use the tool whenever the user asks you to audit, scan, or check a site for accessibility issues.
The tool returns the overall score and a list of the top violated rules with exact counts and
severities. Base your summary strictly on that returned data - do not invent rule names, counts,
or issues that are not present in the tool output."""


def build_agent():
    llm = ChatOllama(model=settings.ollama_text_model, base_url=settings.ollama_host, temperature=0)
    return create_agent(model=llm, tools=[audit_website], system_prompt=SYSTEM_PROMPT)


def run_agent(instruction: str) -> str:
    agent = build_agent()
    result = agent.invoke({"messages": [{"role": "user", "content": instruction}]})
    return result["messages"][-1].content
