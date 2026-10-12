# GeoExpertQueries Benchmark (`25` dev queries · 3-expert consensus golden workflows)

`GeoExpertQueries` evaluates an AI agent's ability to plan and execute open-ended, real-world GIS and spatial-data-science workflows of the kind a domain practitioner would pose — selecting scientifically valid datasets, applying appropriate geodetic projections (CRSs), and following a sound multi-phase analysis. Each query is paired with a **consensus golden workflow** (`Datasets → Phase 1..4 analysis steps → Outputs`) consolidated from **three independent human GIS experts**, and an agent's trajectory is scored against that workflow by an LLM-as-a-Judge.

| Domain | Dev queries |
|---|---|
| Natural Hazards & Crisis Resilience | 11 |
| Public Health | 5 |
| Site Selection & Urban Planning | 8 |
| Operational & Commercial Utilities | 1 |
| **Total** — `10` solvable with current geospatial toolsets, `15` beyond current toolset | **25** |

A further `76` test queries are held out to limit contamination (see [`../docs/PROVENANCE.md §4`](../docs/PROVENANCE.md)).

## What is in this directory

| Path | What it is | Read |
|---|---|---|
| [`dev_queries.json`](dev_queries.json) | The 25 dev cases: `query`, golden workflow, `solvability`, domain (`domain_cluster`) and fine-grained domain (`domain_detail`), and the audit fields (`audit_verdict`, `verified_open_public_datasets`) | this page |
| [`domain_index.md`](domain_index.md) | The domain taxonomy (13 fine-grained domains → 4 domains), the stratified dev / test allocation, and a per-query index with previews | [`domain_index.md`](domain_index.md) |
| [`autorater/`](autorater/README.md) | The two LLM-as-a-Judge prompts (tool-agnostic — used for the Technical Report — and tool-aware), the Likert-3 rubric, and `run_autorater.py`, which runs the judge with the public Gemini API or any LLM you can call from a shell command | [`autorater/README.md`](autorater/README.md); settings used for the report in [`../docs/evaluation_protocol.md`](../docs/evaluation_protocol.md) |

## How the benchmark was built

### 1. Expert authoring

Real-world geospatial analysis prompts were collected from domain practitioners. For every prompt, **three independent GIS specialists** each wrote a complete workflow: the required datasets, the multi-phase processing steps and the final deliverables.

### 2. Consensus golden workflow

The three workflows were merged into one **golden workflow** (`Datasets → Phase 1..4 analysis steps → Outputs`), keeping valid alternative methods and marking non-essential steps as `(Optional)`. Relative dates in the prompts are anchored to explicit windows so that evaluation is reproducible.

### 3. Quality audit

Every prompt was checked for completeness and for grounding in publicly accessible datasets; `101` prompts passed (`audit_verdict: CLEAN_VALID`). Each case is also labelled `solvable` with current geospatial toolsets (10 dev cases) or `beyond_current_toolset` (15), and the judge runner reports the two groups separately.

### 4. Dev / test split

The `101` prompts were split into the released dev set (`25`) and the private test set (`76`), approximately 1:3 and stratified by domain, with a fixed seed. Per-domain counts are in [`domain_index.md`](domain_index.md).

## How to judge an agent

Run your agent on each `case["query"]`, condense its trajectory (tool calls, arguments, code, outputs, final answer) into text, save it as JSON Lines (`{"query_id": ..., "agent_execution_trace": ...}`), then:

```bash
export GEMINI_API_KEY=…                                   # https://aistudio.google.com/apikey
python -m geoexpertqueries.autorater.run_autorater --traces traces.jsonl --output ratings.json
# any other LLM:  --judge command --judge_command "my_llm_cli --model …"
```

The defaults reproduce the Technical Report settings (tool-agnostic prompt, `gemini-3.8-flash`, model-default temperature, `num_runs = 3`, `Today is <date>` header); results are reported overall, by solvability and by domain cluster. Full instructions: [`autorater/README.md`](autorater/README.md); settings used for the report: [`../docs/evaluation_protocol.md`](../docs/evaluation_protocol.md).
