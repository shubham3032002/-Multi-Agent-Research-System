"""
agents/summarizer.py
────────────────────
Summarizer Agent — synthesises search results into a research report.
"""

from __future__ import annotations

from langchain_core.messages import HumanMessage, SystemMessage

from agents.base import BaseAgent
from config.prompts import SUMMARIZER_SYSTEM, SUMMARIZER_USER
from models.state import ResearchState, SearchResult


class SummarizerAgent(BaseAgent):
    """Writes a structured research report from raw search results."""

    @property
    def name(self) -> str:
        return "SUMMARIZER"

    def run(self, state: ResearchState) -> ResearchState:
        self.logger.info("Synthesising search results into report…")

        # Reconstruct SearchResult objects from serialised dicts
        results = [SearchResult(**r) for r in state["search_results"]]
        context = "\n\n---\n\n".join(r.to_context_block() for r in results)

        messages = [
            SystemMessage(content=SUMMARIZER_SYSTEM),
            HumanMessage(content=SUMMARIZER_USER.format(
                query=state["query"],
                context=context,
            )),
        ]

        draft = self.invoke_llm(messages)
        self.logger.info(f"Draft report generated ({len(draft.split())} words)")
        return {**state, "draft_report": draft}
