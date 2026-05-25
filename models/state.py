"""
models/state.py
───────────────
Pydantic schemas for the LangGraph pipeline state.
Using TypedDict for LangGraph compatibility + Pydantic for validation.
"""

from __future__ import annotations

from typing import List, Optional
from typing_extensions import TypedDict
from pydantic import BaseModel, Field
from datetime import datetime


# ── Per-search result ──────────────────────────────────────────────────────

class SearchResult(BaseModel):
    """A single sub-task + its raw search output."""
    task: str
    result: str
    searched_at: datetime = Field(default_factory=datetime.utcnow)

    def to_context_block(self) -> str:
        return f"Sub-task: {self.task}\nFindings:\n{self.result}"


# ── Critic evaluation ──────────────────────────────────────────────────────

class CriticEvaluation(BaseModel):
    """Structured output from the Critic agent."""
    raw: str
    score: int = 0
    improvements: List[str] = Field(default_factory=list)
    verdict: str = "REVISE"   # "APPROVE" | "REVISE"

    @classmethod
    def parse(cls, raw: str) -> "CriticEvaluation":
        """Parse critic raw output into structured fields."""
        score = 0
        improvements: List[str] = []
        verdict = "REVISE"

        for line in raw.splitlines():
            line = line.strip()
            if line.startswith("SCORE:"):
                try:
                    score = int(line.split(":", 1)[1].strip())
                except ValueError:
                    pass
            elif line.startswith("- "):
                improvements.append(line[2:].strip())
            elif line.startswith("VERDICT:"):
                verdict = line.split(":", 1)[1].strip()

        return cls(raw=raw, score=score, improvements=improvements, verdict=verdict)

    @property
    def approved(self) -> bool:
        return "APPROVE" in self.verdict.upper()


# ── LangGraph pipeline state (TypedDict for LangGraph) ────────────────────

class ResearchState(TypedDict):
    query: str
    sub_tasks: List[str]
    search_results: List[dict]          # SearchResult dicts (serialised)
    draft_report: str
    critique: Optional[CriticEvaluation]
    final_report: str
    iteration: int
    metadata: dict                       # timestamps, model info, etc.


# ── Final report schema ────────────────────────────────────────────────────

class ResearchReport(BaseModel):
    """Immutable final output of the research pipeline."""
    query: str
    report: str
    score: int
    iterations: int
    sub_tasks: List[str]
    created_at: datetime = Field(default_factory=datetime.utcnow)

    def to_markdown(self) -> str:
        header = (
            f"# Research Report\n\n"
            f"**Query:** {self.query}  \n"
            f"**Quality Score:** {self.score}/10  \n"
            f"**Revisions:** {self.iterations}  \n"
            f"**Generated:** {self.created_at.strftime('%Y-%m-%d %H:%M UTC')}  \n\n"
            f"---\n\n"
        )
        return header + self.report
