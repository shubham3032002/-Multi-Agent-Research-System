"""
agents/critic.py
────────────────
Critic Agent — evaluates draft reports and decides approve / revise.
"""

from __future__ import annotations

from langchain_core.messages import HumanMessage, SystemMessage

from agents.base import BaseAgent
from config.prompts import CRITIC_SYSTEM, CRITIC_USER
from models.state import ResearchState, CriticEvaluation


class CriticAgent(BaseAgent):
    """Reviews the draft report and returns a structured evaluation."""

    @property
    def name(self) -> str:
        return "CRITIC"

    def run(self, state: ResearchState) -> ResearchState:
        iteration = state.get("iteration", 0) + 1
        self.logger.info(f"Reviewing draft (iteration {iteration})…")

        messages = [
            SystemMessage(content=CRITIC_SYSTEM),
            HumanMessage(content=CRITIC_USER.format(
                query=state["query"],
                draft=state["draft_report"],
            )),
        ]

        raw       = self.invoke_llm(messages)
        eval_obj  = CriticEvaluation.parse(raw)

        self.logger.info(f"Score: {eval_obj.score}/10  |  Verdict: {eval_obj.verdict}")
        for imp in eval_obj.improvements:
            self.logger.debug(f"  • {imp}")

        # Serialise for LangGraph state
        return {
            **state,
            "critique":  eval_obj.model_dump(mode="json"),
            "iteration": iteration,
        }
