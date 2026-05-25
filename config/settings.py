"""
config/settings.py
──────────────────
Centralised configuration via Pydantic BaseSettings.
All values can be overridden by environment variables or a .env file.
"""

from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # ── LLM ────────────────────────────────────────────────
    openai_api_key: str = Field(default="YOUR_KEY_HERE", env="OPENAI_API_KEY")
    planner_model: str = Field(default="gpt-4o-mini", env="PLANNER_MODEL")
    summarizer_model: str = Field(default="gpt-4o-mini", env="SUMMARIZER_MODEL")
    critic_model: str = Field(default="gpt-4o-mini", env="CRITIC_MODEL")

    # ── Pipeline ───────────────────────────────────────────
    max_sub_tasks: int = Field(default=5, env="MAX_SUB_TASKS")
    max_revision_loops: int = Field(default=2, env="MAX_REVISION_LOOPS")
    critic_pass_threshold: int = Field(default=7, env="CRITIC_PASS_THRESHOLD")

    # ── Search ─────────────────────────────────────────────
    search_backend: str = Field(default="duckduckgo", env="SEARCH_BACKEND")
    tavily_api_key: str = Field(default="", env="TAVILY_API_KEY")

    # ── Output ─────────────────────────────────────────────
    reports_dir: str = Field(default="reports", env="REPORTS_DIR")
    log_level: str = Field(default="INFO", env="LOG_LEVEL")

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8", "extra": "ignore"}


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return a cached singleton Settings instance."""
    return Settings()
