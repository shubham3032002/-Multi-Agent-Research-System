"""
agents/reviser.py
─────────────────
Reviser Agent — rewrites the draft report based on critic feedback.
"""

from __future__ import annotations

from langchain_core.messages import HumanMessage, SystemMessage

from agents.base import BaseAgent
from config.prompts import REVISER_SYSTEM, REVISER_USER
from models.state import ResearchState, CriticEvaluation


class ReviserAgent(BaseAgent):
    """Revises the draft based on the Critic's structured feedback."""

    @property
    def name(self) -> str:
        return "REVISER"

    def run(self, state: ResearchState) -> ResearchState:
        self.logger.info("Applying critique and revising report…")

        # Reconstruct CriticEvaluation from dict
        critique_dict = state.get("critique") or {}
        if isinstance(critique_dict, dict):
            critique = CriticEvaluation(**critique_dict)
        else:
            critique = critique_dict  # already an object

        improvements_text = "\n".join(f"- {i}" for i in critique.improvements)
        critique_summary  = (
            f"Score: {critique.score}/10\n"
            f"Required improvements:\n{improvements_text}"
        )

        messages = [
            SystemMessage(content=REVISER_SYSTEM),
            HumanMessage(content=REVISER_USER.format(
                query=state["query"],
                draft=state["draft_report"],
                critique=critique_summary,
            )),
        ]

        revised = self.invoke_llm(messages)
        self.logger.info(f"Revision complete ({len(revised.split())} words)")
        return {**state, "draft_report": revised}
