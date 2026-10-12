# GeoKTools Benchmark (`85` dev queries · `19` templates)

`GeoKTools` evaluates an AI agent's ability to compose **K = 1, 2, 3 or 4 distinct geospatial tools** — administrative-boundary geometry, points-of-interest search and counts, Data Commons demographics, historical weather, climate-risk projections, and flood forecasts — to compute an exact quantitative answer. Every question was generated programmatically from a template, and its golden answer was computed by a reference solver, never by an agent.

| K | Templates | Dev queries |
|---|---|---|
| 1 (single tool) | 2 | 10 |
| 2 (two tools) | 13 | 50 |
| 3 (three tools) | 2 | 15 |
| 4 (four tools) | 2 | 10 |
| **Total** | **19** | **85** |

A further `210` test queries drawn from `72` other templates are held out to limit contamination (see [`../docs/PROVENANCE.md §4`](../docs/PROVENANCE.md)).

## What is in this directory

| Path | What it is | Read |
|---|---|---|
| [`dev_queries.json`](dev_queries.json) | The 85 dev cases: `query`, `golden_answer_raw`, `k_level`, `template_id` (links to the page in `templates/`), `snapshot_date` | this page |
| [`templates/`](templates/README.md) | One Markdown page per template (19): the exact question string, parameter space, step-by-step pseudocode solver, and the dev cases it produced | [`templates/README.md`](templates/README.md) — the index |
| [`scoring/`](scoring/README.md) | `run_llm_judge.py` — the Technical Report protocol (exact match → `1.0`, else element-wise LLM judge) — and `run_scoring.py`, the deterministic offline scorer | [`scoring/README.md`](scoring/README.md); settings used for the report in [`../docs/evaluation_protocol.md`](../docs/evaluation_protocol.md) |

The data sources behind the goldens, with their licences and required notices, are listed in the top-level [`README.md`](../README.md) ("Data Attribution & Terms").

## How the benchmark was built

### 1. Template-based generation

Each question was generated from a template: a question string with `{parameter}` slots and `__` answer blanks, filled with parameters sampled from curated geographic hierarchies and statistical variables. Its golden answer was computed by a reference solver that queried the data sources directly, never by an agent. Each page in [`templates/`](templates/README.md) gives the question string, the parameter space and the solver's steps as pseudocode.

### 2. Dev / test split

The `85` dev / `210` test split was drawn with a fixed seed, allocating `20 %` of the templates per tool tier to the released development set and keeping `80 %` as the private test set.

### 3. Snapshot date

Each case's `snapshot_date` is the date its golden answer was computed.

## How to score an agent

Run your agent on each `case["query"]`, collect the bracketed JSON answers as JSON Lines (`{"query_id": ..., "response": ...}`), then:

```bash
python -m geoktools.scoring.run_llm_judge --predictions answers.jsonl   # Technical Report protocol (GEMINI_API_KEY, or --judge command for any LLM)
python -m geoktools.scoring.run_scoring   --predictions answers.jsonl   # deterministic, offline, no keys
```

Both print accuracy overall and per `K` with 95 % bootstrap confidence intervals. Full instructions: [`scoring/README.md`](scoring/README.md); settings used for the report: [`../docs/evaluation_protocol.md`](../docs/evaluation_protocol.md).
