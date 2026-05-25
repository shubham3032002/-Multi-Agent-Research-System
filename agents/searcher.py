"""
agents/searcher.py
──────────────────
Search Agent — executes web searches for each sub-task in parallel.
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime

from agents.base import BaseAgent
from models.state import ResearchState, SearchResult
from tools.search import get_search_tool


class SearchAgent(BaseAgent):
    """Searches the web for each sub-task concurrently."""

    @property
    def name(self) -> str:
        return "SEARCH"

    def run(self, state: ResearchState) -> ResearchState:
        sub_tasks = state["sub_tasks"]
        self.logger.info(f"Searching {len(sub_tasks)} sub-tasks (parallel)…")

        search_tool = get_search_tool()
        results: list[SearchResult] = [None] * len(sub_tasks)  # type: ignore

        def _search_one(idx: int, task: str) -> tuple[int, SearchResult]:
            self.logger.debug(f"→ {task}")
            result_text = search_tool.search(task)
            return idx, SearchResult(task=task, result=result_text)

        # Run searches in parallel (I/O bound — safe to thread)
        with ThreadPoolExecutor(max_workers=min(len(sub_tasks), 5)) as executor:
            futures = {
                executor.submit(_search_one, i, task): i
                for i, task in enumerate(sub_tasks)
            }
            for future in as_completed(futures):
                idx, result = future.result()
                results[idx] = result

        self.logger.info(f"All {len(results)} searches complete")

        # Serialise to plain dicts for LangGraph state (must be JSON-serialisable)
        serialised = [r.model_dump(mode="json") for r in results]
        return {**state, "search_results": serialised}
