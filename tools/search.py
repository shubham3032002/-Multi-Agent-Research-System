"""
tools/search.py
───────────────
Search tool abstraction.
Supports DuckDuckGo (free, no key) and Tavily (higher quality, needs API key).
The backend is selected via settings.search_backend.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional

from config.settings import get_settings
from utils.logger import AgentLogger

logger = AgentLogger("SEARCH")


# ── Abstract base ──────────────────────────────────────────────────────────

class BaseSearchTool(ABC):
    @abstractmethod
    def search(self, query: str) -> str:
        ...


# ── DuckDuckGo ─────────────────────────────────────────────────────────────

class DuckDuckGoSearch(BaseSearchTool):
    def __init__(self) -> None:
        from langchain_community.tools import DuckDuckGoSearchRun
        self._tool = DuckDuckGoSearchRun()

    def search(self, query: str) -> str:
        try:
            return self._tool.run(query)
        except Exception as exc:
            logger.warning(f"DuckDuckGo search failed: {exc}")
            return f"[Search unavailable: {exc}]"


# ── Tavily ─────────────────────────────────────────────────────────────────

class TavilySearch(BaseSearchTool):
    def __init__(self, api_key: str) -> None:
        from langchain_community.tools.tavily_search import TavilySearchResults
        self._tool = TavilySearchResults(tavily_api_key=api_key, max_results=5)

    def search(self, query: str) -> str:
        try:
            results = self._tool.run(query)
            if isinstance(results, list):
                return "\n\n".join(
                    f"[{r.get('title', '')}]\n{r.get('content', '')}"
                    for r in results
                )
            return str(results)
        except Exception as exc:
            logger.warning(f"Tavily search failed: {exc}")
            return f"[Search unavailable: {exc}]"


# ── Factory ────────────────────────────────────────────────────────────────

def get_search_tool() -> BaseSearchTool:
    """Return the configured search backend."""
    settings = get_settings()
    backend  = settings.search_backend.lower()

    if backend == "tavily":
        if not settings.tavily_api_key:
            logger.warning("Tavily selected but TAVILY_API_KEY is empty — falling back to DuckDuckGo.")
            return DuckDuckGoSearch()
        logger.info("Search backend: Tavily")
        return TavilySearch(api_key=settings.tavily_api_key)

    logger.info("Search backend: DuckDuckGo")
    return DuckDuckGoSearch()
