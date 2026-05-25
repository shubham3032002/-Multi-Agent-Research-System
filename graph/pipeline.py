"""
graph/pipeline.py
─────────────────
LangGraph StateGraph pipeline — wires all agents together.

Flow:
    planner → searcher → summarizer → critic
                                         │
                              ┌──────────┴──────────┐
                           REVISE               APPROVE
                              │                     │
                           reviser             finalise → END
                              │
                           (back to critic, max N loops)
"""

from __future__ import annotations

from langgraph.graph import StateGraph, END

from agents import (
    PlannerAgent,
    SearchAgent,
    SummarizerAgent,
    CriticAgent,
    ReviserAgent,
)
from config.settings import get_settings
from models.state import ResearchState, CriticEvaluation
from utils.logger import AgentLogger

logger = AgentLogger("PIPELINE")


# ── Finalise node (inline — no LLM call needed) ────────────────────────────

def finalise_node(state: ResearchState) -> ResearchState:
    logger.info("Report approved — finalising.")
    return {**state, "final_report": state["draft_report"]}


# ── Routing function ───────────────────────────────────────────────────────

def route_after_critic(state: ResearchState) -> str:
    settings  = get_settings()
    iteration = state.get("iteration", 0)

    critique_data = state.get("critique")
    if isinstance(critique_data, dict):
        eval_obj = CriticEvaluation(**critique_data)
    elif isinstance(critique_data, CriticEvaluation):
        eval_obj = critique_data
    else:
        return "finalise"

    if eval_obj.approved or iteration >= settings.max_revision_loops:
        reason = "approved" if eval_obj.approved else f"max iterations ({settings.max_revision_loops}) reached"
        logger.info(f"Routing → finalise ({reason})")
        return "finalise"

    logger.info(f"Routing → revise (score={eval_obj.score}, iteration={iteration})")
    return "revise"


# ── Graph builder ──────────────────────────────────────────────────────────

def build_pipeline() -> StateGraph:
    """Compile and return the full research pipeline graph."""
    graph = StateGraph(ResearchState)

    # Instantiate agents
    planner    = PlannerAgent()
    searcher   = SearchAgent()
    summarizer = SummarizerAgent()
    critic     = CriticAgent()
    reviser    = ReviserAgent()

    # Register nodes
    graph.add_node("planner",    planner)
    graph.add_node("searcher",   searcher)
    graph.add_node("summarizer", summarizer)
    graph.add_node("critic",     critic)
    graph.add_node("revise",     reviser)
    graph.add_node("finalise",   finalise_node)

    # Entry point
    graph.set_entry_point("planner")

    # Fixed edges
    graph.add_edge("planner",    "searcher")
    graph.add_edge("searcher",   "summarizer")
    graph.add_edge("summarizer", "critic")
    graph.add_edge("revise",     "critic")
    graph.add_edge("finalise",   END)

    # Conditional routing after critic
    graph.add_conditional_edges(
        "critic",
        route_after_critic,
        {"finalise": "finalise", "revise": "revise"},
    )

    return graph.compile()
