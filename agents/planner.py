"""
agents/planner.py
─────────────────
Planner Agent — decomposes the research query into focused sub-tasks.
"""

from __future__ import annotations

import json

from langchain_core.messages import HumanMessage, SystemMessage

from agents.base import BaseAgent
from config.prompts import PLANNER_SYSTEM, PLANNER_USER
from models.state import ResearchState


class PlannerAgent(BaseAgent):
    """Breaks a research query into searchable sub-tasks."""

    @property
    def name(self) -> str:
        return "PLANNER"

    def run(self, state: ResearchState) -> ResearchState:
        self.logger.info(f"Decomposing query: '{state['query']}'")
        max_tasks = self.settings.max_sub_tasks

        messages = [
            SystemMessage(content=PLANNER_SYSTEM),
            HumanMessage(content=PLANNER_USER.format(
                query=state["query"],
                max_sub_tasks=max_tasks,
            )),
        ]

        raw = self.invoke_llm(messages)
        sub_tasks = self._parse_sub_tasks(raw)

        self.logger.info(f"Generated {len(sub_tasks)} sub-tasks")
        for i, task in enumerate(sub_tasks, 1):
            self.logger.debug(f"  {i}. {task}")

        return {**state, "sub_tasks": sub_tasks}

    def _parse_sub_tasks(self, raw: str) -> list[str]:
        """Robustly parse the JSON array from the LLM response."""
        clean = raw.replace("```json", "").replace("```", "").strip()
        try:
            tasks = json.loads(clean)
            if isinstance(tasks, list):
                return [str(t).strip() for t in tasks if t]
        except json.JSONDecodeError:
            pass
        # Fallback: split by newlines / bullets
        lines = [
            line.strip().lstrip("•-–*0123456789.)").strip()
            for line in raw.splitlines()
            if line.strip()
        ]
        return [l for l in lines if len(l) > 5][: self.settings.max_sub_tasks]
