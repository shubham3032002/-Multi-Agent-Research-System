"""
agents/base.py
──────────────
Abstract base class for all agents.
Provides shared LLM initialisation and a standard invoke interface.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from langchain_openai import ChatOpenAI
from langchain_core.messages import BaseMessage

from config.settings import get_settings
from models.state import ResearchState
from utils.logger import AgentLogger


class BaseAgent(ABC):
    """
    All pipeline agents inherit from this class.

    Subclasses must implement:
        - name (str property)
        - run(state) -> ResearchState
    """

    def __init__(self, model_override: str | None = None, temperature: float = 0.3) -> None:
        settings = get_settings()
        self.settings  = settings
        self.logger    = AgentLogger(self.name, settings.log_level)
        self._model    = model_override or settings.planner_model
        self._temperature = temperature

    @property
    @abstractmethod
    def name(self) -> str:
        """Agent identifier used in logs and metadata."""
        ...

    def get_llm(self, temperature: float | None = None) -> ChatOpenAI:
        return ChatOpenAI(
            model=self._model,
            temperature=temperature if temperature is not None else self._temperature,
            openai_api_key=self.settings.openai_api_key,
        )

    def invoke_llm(self, messages: list[BaseMessage]) -> str:
        """Call the LLM and return the text content."""
        llm      = self.get_llm()
        response = llm.invoke(messages)
        return response.content.strip()

    @abstractmethod
    def run(self, state: ResearchState) -> ResearchState:
        """Execute the agent and return an updated state."""
        ...

    def __call__(self, state: ResearchState) -> ResearchState:
        """Makes the agent directly callable as a LangGraph node."""
        return self.run(state)
