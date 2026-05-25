"""
utils/file_helpers.py
─────────────────────
Report persistence utilities.
"""

import os
import re
from datetime import datetime
from pathlib import Path

from .logger import AgentLogger

logger = AgentLogger("PIPELINE")


def slugify(text: str, max_len: int = 50) -> str:
    """Convert a string to a safe filename slug."""
    slug = re.sub(r"[^\w\s-]", "", text.lower())
    slug = re.sub(r"[\s_-]+", "_", slug).strip("_")
    return slug[:max_len]


def save_report(query: str, content: str, reports_dir: str = "reports") -> Path:
    """
    Save a markdown report to disk.
    Returns the path of the saved file.
    """
    Path(reports_dir).mkdir(parents=True, exist_ok=True)
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    filename  = f"{timestamp}_{slugify(query)}.md"
    filepath  = Path(reports_dir) / filename
    filepath.write_text(content, encoding="utf-8")
    logger.info(f"Report saved → {filepath}")
    return filepath
