"""
utils/logger.py
───────────────
Structured, coloured console logger used across all agents.
"""

import logging
import sys
from typing import Optional

# ANSI colour codes
RESET  = "\033[0m"
BOLD   = "\033[1m"
CYAN   = "\033[36m"
GREEN  = "\033[32m"
YELLOW = "\033[33m"
RED    = "\033[31m"
BLUE   = "\033[34m"
DIM    = "\033[2m"

AGENT_COLOURS = {
    "PLANNER":    CYAN,
    "SEARCH":     BLUE,
    "SUMMARIZER": GREEN,
    "CRITIC":     YELLOW,
    "REVISER":    YELLOW,
    "FINALISER":  GREEN,
    "PIPELINE":   BOLD,
}

ICONS = {
    "PLANNER":    "🧠",
    "SEARCH":     "🔍",
    "SUMMARIZER": "📝",
    "CRITIC":     "🔎",
    "REVISER":    "✏️ ",
    "FINALISER":  "✅",
    "PIPELINE":   "🚀",
}


class AgentFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        agent = getattr(record, "agent", "PIPELINE")
        colour = AGENT_COLOURS.get(agent, RESET)
        icon   = ICONS.get(agent, "•")
        level  = record.levelname
        msg    = record.getMessage()

        if level == "DEBUG":
            return f"{DIM}  {msg}{RESET}"
        if level == "WARNING":
            return f"{YELLOW}⚠  {msg}{RESET}"
        if level == "ERROR":
            return f"{RED}✖  {msg}{RESET}"

        return f"{colour}{icon}  [{agent}] {msg}{RESET}"


def get_logger(name: str, level: str = "INFO") -> logging.Logger:
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(AgentFormatter())
        logger.addHandler(handler)
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))
    logger.propagate = False
    return logger


class AgentLogger:
    """Thin wrapper that injects `agent` into every log record."""

    def __init__(self, agent_name: str, log_level: str = "INFO"):
        self._logger = get_logger(agent_name, log_level)
        self._agent  = agent_name

    def _log(self, level: str, msg: str) -> None:
        extra = {"agent": self._agent}
        getattr(self._logger, level)(msg, extra=extra)

    def info(self, msg: str)    -> None: self._log("info",    msg)
    def debug(self, msg: str)   -> None: self._log("debug",   msg)
    def warning(self, msg: str) -> None: self._log("warning", msg)
    def error(self, msg: str)   -> None: self._log("error",   msg)
