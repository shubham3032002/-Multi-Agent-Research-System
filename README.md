# 🤖 Multi-Agent Research System

> **LangChain + LangGraph** — Production-grade multi-agent pipeline for autonomous web research.

---

## Architecture

```
research_agent/
├── agents/                  # Individual agent classes
│   ├── base.py              # Abstract BaseAgent (LLM, logging, interface)
│   ├── planner.py           # Decomposes query → sub-tasks
│   ├── searcher.py          # Parallel web search per sub-task
│   ├── summarizer.py        # Synthesises results → draft report
│   ├── critic.py            # Scores draft (1–10), APPROVE / REVISE
│   └── reviser.py           # Rewrites draft based on critique
│
├── config/
│   ├── settings.py          # Pydantic BaseSettings (env / .env)
│   └── prompts.py           # All LLM prompt templates
│
├── graph/
│   └── pipeline.py          # LangGraph StateGraph wiring
│
├── models/
│   └── state.py             # Pydantic schemas: ResearchState, CriticEvaluation, …
│
├── tools/
│   └── search.py            # Search tool abstraction (DuckDuckGo / Tavily)
│
├── utils/
│   ├── logger.py            # Structured coloured AgentLogger
│   └── file_helpers.py      # Report persistence
│
├── tests/
│   └── test_agents.py       # Unit tests (pytest)
│
├── reports/                 # Saved markdown reports (git-ignored)
├── main.py                  # CLI entry point
├── .env.example
└── requirements.txt
```

---

## Agent Pipeline

```
User Query
    │
    ▼
┌─────────────┐
│  🧠 Planner  │  Breaks query into 3–5 searchable sub-tasks
└──────┬──────┘
       │
       ▼
┌──────────────┐
│ 🔍 Searcher   │  Parallel DuckDuckGo / Tavily searches
└──────┬───────┘
       │
       ▼
┌────────────────┐
│ 📝 Summarizer   │  Writes structured report from raw results
└──────┬─────────┘
       │
       ▼
┌─────────────┐
│ 🔎 Critic    │  Scores 1–10  →  APPROVE or REVISE
└──────┬──────┘
       │
   REVISE? ──────► ✏️ Reviser → loops back to Critic (max N times)
       │
   APPROVE
       │
       ▼
  ✅ Final Report
```

---

## Quick Start

```bash
# 1. Clone & enter project
cd research_agent

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment
cp .env.example .env
# Edit .env and set OPENAI_API_KEY

# 4. Run
python main.py "What are the latest advancements in quantum computing?"

# Save report to file
python main.py "LLM fine-tuning best practices 2024" --save
```

---

## Configuration

All settings are in `.env` (copy from `.env.example`):

| Variable | Default | Description |
|---|---|---|
| `OPENAI_API_KEY` | — | Required |
| `PLANNER_MODEL` | `gpt-4o-mini` | Model for Planner |
| `SUMMARIZER_MODEL` | `gpt-4o-mini` | Model for Summarizer |
| `CRITIC_MODEL` | `gpt-4o-mini` | Model for Critic |
| `MAX_SUB_TASKS` | `5` | Max search sub-tasks |
| `MAX_REVISION_LOOPS` | `2` | Max revision iterations |
| `CRITIC_PASS_THRESHOLD` | `7` | Min score to auto-approve |
| `SEARCH_BACKEND` | `duckduckgo` | `duckduckgo` or `tavily` |
| `REPORTS_DIR` | `reports` | Output folder for saved reports |
| `LOG_LEVEL` | `INFO` | `DEBUG` / `INFO` / `WARNING` |

---

## Running Tests

```bash
pytest tests/ -v
```

---

## Extending the System

| Goal | Where to change |
|---|---|
| Add a new agent | Create `agents/my_agent.py`, extend `BaseAgent`, register in `graph/pipeline.py` |
| Change prompts | Edit `config/prompts.py` only |
| Swap search engine | Add backend in `tools/search.py`, set `SEARCH_BACKEND` in `.env` |
| Add Tavily search | Set `SEARCH_BACKEND=tavily` and `TAVILY_API_KEY=tvly-...` in `.env` |
| Use GPT-4o for quality | Set `SUMMARIZER_MODEL=gpt-4o` in `.env` |
| Add streaming output | Replace `invoke_llm` in `agents/base.py` with streaming variant |
