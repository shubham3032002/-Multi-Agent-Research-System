"""
main.py
───────
CLI entry point for the Multi-Agent Research System.

Usage:
    python main.py "Your research query here"
    python main.py --query "Your query" --save
    python main.py --help
"""

from __future__ import annotations

import argparse
import sys
import time
from datetime import datetime

from config.settings import get_settings
from graph.pipeline import build_pipeline
from models.state import ResearchState, CriticEvaluation, ResearchReport
from utils.logger import AgentLogger, get_logger
from utils.file_helpers import save_report

logger = AgentLogger("PIPELINE")


# ──────────────────────────────────────────────────────────────────────────
# Core runner
# ──────────────────────────────────────────────────────────────────────────

def run_research(query: str, save: bool = False) -> ResearchReport:
    """
    Execute the full multi-agent research pipeline.

    Args:
        query: The research question to investigate.
        save:  If True, write the report to the reports/ directory.

    Returns:
        ResearchReport with the final report and metadata.
    """
    settings = get_settings()
    start    = time.perf_counter()

    _print_banner(query)

    pipeline = build_pipeline()

    initial_state: ResearchState = {
        "query":          query,
        "sub_tasks":      [],
        "search_results": [],
        "draft_report":   "",
        "critique":       None,
        "final_report":   "",
        "iteration":      0,
        "metadata":       {"started_at": datetime.utcnow().isoformat()},
    }

    final_state = pipeline.invoke(initial_state)

    elapsed = time.perf_counter() - start

    # Build report object
    critique_data = final_state.get("critique") or {}
    if isinstance(critique_data, dict) and critique_data:
        score = CriticEvaluation(**critique_data).score
    else:
        score = 0

    report = ResearchReport(
        query=query,
        report=final_state["final_report"],
        score=score,
        iterations=final_state.get("iteration", 0),
        sub_tasks=final_state.get("sub_tasks", []),
    )

    _print_report(report, elapsed)

    if save:
        path = save_report(
            query=query,
            content=report.to_markdown(),
            reports_dir=settings.reports_dir,
        )
        print(f"\n💾  Saved → {path}")

    return report


# ──────────────────────────────────────────────────────────────────────────
# Display helpers
# ──────────────────────────────────────────────────────────────────────────

def _print_banner(query: str) -> None:
    width = 62
    print("\n" + "═" * width)
    print("  🤖  MULTI-AGENT RESEARCH SYSTEM")
    print("  LangChain + LangGraph  |  Research Pipeline v1.0")
    print("═" * width)
    print(f"\n  📌  Query: {query}\n")


def _print_report(report: ResearchReport, elapsed: float) -> None:
    width = 62
    print("\n" + "═" * width)
    print("  📄  FINAL RESEARCH REPORT")
    print(f"  Score: {report.score}/10  |  Iterations: {report.iterations}  |  Time: {elapsed:.1f}s")
    print("═" * width)
    print(report.report)
    print("═" * width + "\n")


# ──────────────────────────────────────────────────────────────────────────
# CLI
# ──────────────────────────────────────────────────────────────────────────

def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="research_agent",
        description="Multi-Agent Research System powered by LangChain + LangGraph",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py "Latest advancements in quantum computing 2024"
  python main.py --query "Best practices for LLM fine-tuning" --save
        """,
    )
    parser.add_argument(
        "query",
        nargs="?",
        help="Research query (positional)",
    )
    parser.add_argument(
        "-q", "--query",
        dest="query_flag",
        metavar="QUERY",
        help="Research query (flag form)",
    )
    parser.add_argument(
        "-s", "--save",
        action="store_true",
        default=False,
        help="Save the final report to reports/ directory",
    )
    return parser.parse_args()


def main() -> None:
    args  = _parse_args()
    query = args.query or args.query_flag

    if not query:
        # Default demo query when run without arguments
        query = "What are the latest advancements in quantum computing and their real-world applications in 2024?"

    run_research(query=query, save=args.save)


if __name__ == "__main__":
    main()
