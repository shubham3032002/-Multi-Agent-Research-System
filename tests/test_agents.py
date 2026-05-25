"""
tests/test_agents.py
────────────────────
Unit tests for agent logic and model parsing.
Run with: pytest tests/ -v
"""

import pytest
from unittest.mock import MagicMock, patch

from models.state import CriticEvaluation, SearchResult, ResearchReport
from datetime import datetime


# ── CriticEvaluation.parse ─────────────────────────────────────────────────

class TestCriticEvaluationParse:

    def test_parse_approve(self):
        raw = (
            "SCORE: 8\n"
            "IMPROVEMENTS:\n"
            "- Add more recent data\n"
            "- Clarify methodology\n"
            "VERDICT: APPROVE"
        )
        ev = CriticEvaluation.parse(raw)
        assert ev.score == 8
        assert ev.verdict == "APPROVE"
        assert ev.approved is True
        assert len(ev.improvements) == 2

    def test_parse_revise(self):
        raw = (
            "SCORE: 5\n"
            "IMPROVEMENTS:\n"
            "- Missing key findings\n"
            "- No citations\n"
            "- Executive summary too vague\n"
            "VERDICT: REVISE"
        )
        ev = CriticEvaluation.parse(raw)
        assert ev.score == 5
        assert ev.approved is False
        assert len(ev.improvements) == 3

    def test_parse_missing_score(self):
        """Should not crash on malformed output."""
        ev = CriticEvaluation.parse("VERDICT: APPROVE")
        assert ev.score == 0
        assert ev.approved is True

    def test_parse_empty(self):
        ev = CriticEvaluation.parse("")
        assert ev.score == 0
        assert ev.approved is False


# ── SearchResult ───────────────────────────────────────────────────────────

class TestSearchResult:

    def test_to_context_block(self):
        sr = SearchResult(task="What is quantum computing?", result="Quantum computing uses qubits…")
        block = sr.to_context_block()
        assert "Sub-task:" in block
        assert "What is quantum computing?" in block
        assert "Quantum computing uses qubits" in block

    def test_serialise_roundtrip(self):
        sr   = SearchResult(task="test task", result="test result")
        data = sr.model_dump(mode="json")
        sr2  = SearchResult(**data)
        assert sr2.task == sr.task
        assert sr2.result == sr.result


# ── ResearchReport ─────────────────────────────────────────────────────────

class TestResearchReport:

    def test_to_markdown_contains_query(self):
        report = ResearchReport(
            query="test query",
            report="# Report content",
            score=8,
            iterations=1,
            sub_tasks=["task 1", "task 2"],
        )
        md = report.to_markdown()
        assert "test query" in md
        assert "8/10" in md
        assert "# Report content" in md


# ── Planner agent parsing ──────────────────────────────────────────────────

class TestPlannerParsing:

    def _make_planner(self):
        """Import here to avoid settings issues at collection time."""
        from agents.planner import PlannerAgent
        with patch("agents.base.get_settings") as mock_settings:
            mock_settings.return_value = MagicMock(
                openai_api_key="test", planner_model="gpt-4o-mini",
                log_level="INFO", max_sub_tasks=5,
            )
            return PlannerAgent()

    def test_parse_valid_json(self):
        planner = self._make_planner()
        raw = '["task one", "task two", "task three"]'
        result = planner._parse_sub_tasks(raw)
        assert result == ["task one", "task two", "task three"]

    def test_parse_json_with_fences(self):
        planner = self._make_planner()
        raw = '```json\n["task one", "task two"]\n```'
        result = planner._parse_sub_tasks(raw)
        assert result == ["task one", "task two"]

    def test_parse_fallback_lines(self):
        planner = self._make_planner()
        raw = "- What is quantum computing?\n- Who invented it?\n- What are use cases?"
        result = planner._parse_sub_tasks(raw)
        assert len(result) == 3
        assert "What is quantum computing?" in result
