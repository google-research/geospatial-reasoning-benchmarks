# Geospatial Reasoning Benchmarks (`GeoKTools` & `GeoExpertQueries`)

Official open-source benchmark release accompanying the Technical Report **Google Earth AI Geospatial Reasoning Agent: Capabilities and a Systematic Evaluation**.

This repository provides the **Development Splits**, **Question-Template Specifications with Reference Pseudocode Solvers**, **Consensus Expert Golden Workflows**, **LLM-as-a-Judge Autorater Prompts and Runners**, a **Deterministic Scoring Module**, and **Construction/Auditing Documentation** for two complementary geospatial AI benchmarks:

1. **`GeoKTools`** — Programmatically generated, ground-truth-verified multi-tool geospatial reasoning queries spanning K ∈ {1, 2, 3, 4} distinct tool families (`85` dev queries from `19` question templates; `210` held-out test queries).
2. **`GeoExpertQueries`** — Open-ended, real-world GIS analyst workflows authored and cross-verified by 3 independent human geospatial experts (`25` dev queries stratified across 4 domains; `76` held-out test queries).

> **Held-out test splits.** The test splits (and the 72 test-only `GeoKTools` templates) are kept private to limit contamination. Each released `GeoKTools` template is documented as a specification with reference pseudocode in [`geoktools/templates/`](geoktools/templates/README.md); see [`docs/PROVENANCE.md`](docs/PROVENANCE.md) for where each file comes from.

---

## 📊 Benchmark Summary

| Benchmark | Released Dev Split | Held-Out Test Split (Withheld) | Target Skill | Primary Scoring Method |
|---|---|---|---|---|
| **`GeoKTools`** | **85 queries** (`K=1`: 10, `K=2`: 50, `K=3`: 15, `K=4`: 10)<br/>**19 question templates** | 210 queries (`K=1`: 30, `K=2`: 100, `K=3`: 50, `K=4`: 30)<br/>72 templates | Multi-step compositional tool calling & exact numerical/spatial computation | Exact match → `1.0`, else element-wise LLM-as-a-Judge (Gemini 3.8 Flash) — as in the report; deterministic offline scorer also provided (`10%` tolerance + `1 - MAPE`; `ROUGE-L` for strings) |
| **`GeoExpertQueries`** | **25 queries** (`10` solvable, `15` beyond current toolset)<br/>Stratified across 4 domains (`11 / 5 / 8 / 1`) | 76 queries (`101` audited prompts in total) | End-to-end GIS analytical methodology, dataset selection, & CRS/spatial rigor | LLM-as-a-Judge (`Likert-3` scale: `0.0`, `0.5`, `1.0`) across 3 dimensions (`Tool-Agnostic` & `Tool-Aware`) |

---

## 📁 Repository Layout

```text
geospatial-reasoning-benchmarks/
├── README.md                                  # Overview, quick start, and layout
├── LICENSE                                    # Apache License 2.0 (source code)
├── LICENSE-DATA                               # CC BY 4.0 (data and other non-source materials; see "License")
├── CITATION.bib                               # BibTeX citation
├── CONTRIBUTING.md                            # Contribution guidelines
│
├── geoktools/                                 # Benchmark 1: Multi-Tool Compositional Queries
│   ├── README.md                              # Overview, how the benchmark was built (generation, split), how to score
│   ├── dev_queries.json                       # 85 Dev queries with deterministic golden answers
│   ├── templates/                             # 19 Markdown template specs + pseudocode solvers
│   │   ├── README.md                          # Template index
│   │   ├── k1/                                # Single-tool templates (2)
│   │   ├── k2/                                # Double-tool templates (13, 1 earlier-wording variant marked ⚠️)
│   │   ├── k3/                                # Triple-tool templates (2)
│   │   └── k4/                                # Four-tool templates (2)
│   └── scoring/
│       ├── README.md                          # Scoring documentation (report protocol + deterministic scorer)
│       ├── requirements.txt                   # numpy, rouge-score
│       ├── scoring_functions.py               # Exact MAPE + ROUGE-L evaluation functions (deterministic)
│       ├── run_scoring.py                     # CLI: deterministic scorer, per-K accuracy + CIs (offline)
│       ├── llm_judge_system_prompt.txt        # System prompt of the GeoKTools LLM judge (report protocol)
│       └── run_llm_judge.py                   # CLI: exact match → 1.0, else LLM judge (Gemini API or any LLM)
│
├── geoexpertqueries/                          # Benchmark 2: Expert GIS Workflows
│   ├── README.md                              # Overview, how the benchmark was built (3-expert authoring, consensus, audit, split), how to judge
│   ├── dev_queries.json                       # 25 Dev queries + 3-expert consensus golden workflows
│   ├── domain_index.md                        # Domain taxonomy (13 fine-grained → 4 domains), dev/test allocation & per-query index
│   └── autorater/
│       ├── README.md                          # LLM-as-a-Judge evaluation protocol
│       ├── requirements.txt                   # google-genai (only for the Gemini judge backend)
│       ├── workflow_autorater_prompt.txt       # Tool-Aware autorater prompt (rendered)
│       ├── tool_agnostic_autorater_prompt.txt  # Tool-Agnostic autorater prompt (rendered)
│       ├── likert_scales.json                 # Likert-3 scale rubrics & run configurations
│       └── run_autorater.py                   # CLI: run the judge (Gemini API or any LLM command)
│
├── tests/                                     # Unit tests for the scoring and judge code (no network, no API key)
│
└── docs/                                      # Cross-benchmark documentation
    ├── PROVENANCE.md                          # Where each file comes from; snapshot dates and reproducibility
    └── evaluation_protocol.md                 # Scoring pipeline, judge settings used for the report, confidence intervals
```

---

## 🚀 Quick Start

Everything below runs from the repository root with Python ≥ 3.10.

### 1. Score your agent on `GeoKTools`

Run your agent on each `case["query"]` in [`geoktools/dev_queries.json`](geoktools/dev_queries.json). Each query asks for a JSON list that fills the `__` blanks (e.g. `[-71.09]` for `geoktools_dev_000`). Save the final lists as JSON Lines:

```jsonl
{"query_id": "geoktools_dev_000", "response": "[-71.09]"}
```

The report protocol (a) uses the response as given, so save just the final list. The deterministic scorer (b) also accepts free text and parses the span from the first `[` to the last `]` as the answer list.

**(a) Technical Report protocol — exact match, else LLM-as-a-Judge.** This is how the numbers in the report were produced: a response that exactly matches the reference (after whitespace/JSON normalisation) scores `1.0` without a judge; anything else is compared element-wise by a Gemini 3.8 Flash judge using the system prompt in [`geoktools/scoring/llm_judge_system_prompt.txt`](geoktools/scoring/llm_judge_system_prompt.txt):

```bash
pip install -r geoktools/scoring/requirements.txt -r geoexpertqueries/autorater/requirements.txt   # numpy, rouge-score, google-genai
export GEMINI_API_KEY=…                                      # https://aistudio.google.com/apikey
python -m geoktools.scoring.run_llm_judge --predictions my_agent_outputs.jsonl --output results.json
```

Any other LLM can be used as the judge via `--judge command --judge_command "my_llm_cli …"` (prompt on stdin, JSON reply on stdout).

**(b) Deterministic scorer — offline, no API keys.** A fully reproducible alternative (`10%` relative tolerance, `1 − MAPE` partial credit, ROUGE‑L for strings) that agrees with the judge on well-formed answers but does not require a model:

```bash
pip install -r geoktools/scoring/requirements.txt          # numpy, rouge-score
python -m geoktools.scoring.run_scoring --predictions my_agent_outputs.jsonl --output results.json
```

Both runners print macro-average accuracy overall and per `K` with 95% bootstrap confidence intervals and write per-case scores to `results.json`; see [`geoktools/scoring/README.md`](geoktools/scoring/README.md). State which protocol you used when reporting numbers. To call the deterministic scorer from your own code:

```python
from geoktools.scoring.scoring_functions import score_structured_answer
score = score_structured_answer(gold_response=case["golden_answer_raw"], response=model_output, tolerance_ratio=0.10)
```

### 2. Judge your agent on `GeoExpertQueries` (LLM-as-a-Judge, bring your own model)

Run your agent on each `case["query"]` in [`geoexpertqueries/dev_queries.json`](geoexpertqueries/dev_queries.json) and condense its trajectory (tool calls, arguments, code, outputs, final answer) into text. Save as JSON Lines:

```jsonl
{"query_id": "geoexpert_dev_000", "agent_execution_trace": "…"}
```

Then run the judge. With the public Gemini API (what the Technical Report used, `num_runs=3`):

```bash
pip install -r geoexpertqueries/autorater/requirements.txt   # google-genai
export GEMINI_API_KEY=…                                      # https://aistudio.google.com/apikey
python -m geoexpertqueries.autorater.run_autorater --traces my_agent_traces.jsonl --output ratings.json
```

Or with **any other LLM** — the runner pipes the rendered prompt to a command of your choice on stdin and reads the reply from stdout:

```bash
python -m geoexpertqueries.autorater.run_autorater --traces my_agent_traces.jsonl \
    --judge command --judge_command "my_llm_cli --model whatever"
```

The judge reads [`tool_agnostic_autorater_prompt.txt`](geoexpertqueries/autorater/tool_agnostic_autorater_prompt.txt) (default) or `--prompt workflow` (which also needs `--tool_manifest`, a text list of your agent's tools) and ends its reply with a score of 0, 1 or 2; the runner maps `0 → 0.0`, `1 → 0.5`, `2 → 1.0`, averages the runs and reports means overall, by solvability and by domain cluster. Judge model, temperature and prompt are recorded in the output so results are comparable; see [`docs/evaluation_protocol.md`](docs/evaluation_protocol.md) for the settings used in the report.

### 3. How each `GeoKTools` golden answer was computed

Each `GeoKTools` case names its `template_id`; the matching file in [`geoktools/templates/`](geoktools/templates/README.md) gives the question template, the parameter space and the exact computation behind the golden answer as pseudocode, with the data sources it reads (listed under "Data Attribution & Terms" below). The golden answers are a fixed snapshot (per-case `snapshot_date`).

---

## 🗺️ Data Attribution & Terms

`GeoKTools` was built from the public data sources below; Google Maps Data was also used.

- **Public data sources.** Some `GeoKTools` golden answers are, or are computed from, values from these datasets. These values are not covered by this repository's Apache 2.0 or CC BY 4.0 licences; they remain under their providers' licences and terms, and we changed them (aggregated, differenced, rounded or ranked) to produce the answers.
  - *Administrative boundaries:* Data from [Who's On First](https://whosonfirst.org/) ([licence](https://whosonfirst.org/docs/licenses/)). Includes data from foursquare [Quattroshapes](https://github.com/foursquare/quattroshapes) (CC BY 2.0) and [GeoNames](https://www.geonames.org/) (CC BY 4.0), with US Census Bureau geometry (public domain) underneath for US states and counties. US Census Bureau ZIP Code Tabulation Areas (TIGER/Line, public domain), via BigQuery public datasets.
  - *Statistics:* [Data Commons](https://datacommons.org/) (CC BY 4.0), with underlying data from the U.S. Census Bureau American Community Survey and population estimates.
  - *Weather:* ERA5-Land daily aggregates (Earth Engine `ECMWF/ERA5_LAND/DAILY_AGGR`). Contains modified Copernicus Climate Change Service information 2026. Neither the European Commission nor ECMWF is responsible for any use that may be made of the Copernicus information or data it contains. Muñoz Sabater, J. (2019): ERA5-Land hourly data from 1950 to present. Copernicus Climate Change Service (C3S) Climate Data Store (CDS). [doi:10.24381/cds.e2161bac](https://doi.org/10.24381/cds.e2161bac).
  - *Climate projections:* NASA Earth Exchange Global Daily Downscaled Projections (NEX-GDDP-CMIP6, Earth Engine `NASA/GDDP-CMIP6`); Thrasher, B. et al. (2022), Scientific Data 9, 262, [doi:10.1038/s41597-022-01393-4](https://doi.org/10.1038/s41597-022-01393-4). We acknowledge the World Climate Research Programme and the climate modelling groups for producing and making available their CMIP6 model output.
  - *Water stress:* WRI Aqueduct 4.0 (Earth Engine `WRI/Aqueduct_Water_Risk/V4/future_annual`, CC BY 4.0); Kuzma, S. et al. (2023), Aqueduct 4.0: Updated decision-relevant global water risk indicators, World Resources Institute, [doi:10.46830/writn.23.00061](https://doi.org/10.46830/writn.23.00061).
  - *Floods:* [Google Flood Forecasting](https://sites.research.google/floods/) inundation data (CC BY 4.0).
  - `GeoExpertQueries` names public datasets in its golden workflows (`verified_open_public_datasets`) but contains no values from them.
- **Google Maps Data.** Google Maps Data was also used to build 62 `GeoKTools` cases (points of interest, and the location of named places), and some golden answers contain values derived from it: POI counts, distances to POIs and, in 8 cases, a POI display name. This content is **not** licensed under Apache 2.0 or CC BY 4.0: its use is subject to the [Google Maps/Google Earth Additional Terms of Service](https://maps.google.com/help/terms_maps/), and it is provided solely to allow evaluation with this benchmark's golden answers.
- **Services used by the code.** The only code in this repository is the scoring and judging code. The LLM judge and autorater runners call the [Gemini API](https://ai.google.dev/gemini-api/terms) only when you select that backend and supply your own key (any other LLM can be used instead); the deterministic scorer calls no service.
- **Intended use.** This benchmark is intended for the **evaluation** of geospatial agents. We ask that you do not use it as training data, so that results stay comparable. This is a request, not a licence condition.

## 📄 License

Copyright 2026 Google LLC

All source code in this repository (`*.py` files and `requirements.txt` files) is licensed under the Apache License, Version 2.0; see [`LICENSE`](LICENSE) or https://www.apache.org/licenses/LICENSE-2.0.

The non-source code materials in this project are licensed under Creative Commons - Attribution CC-BY 4.0, https://creativecommons.org/licenses/by/4.0/legalcode; see [`LICENSE-DATA`](LICENSE-DATA). This covers the benchmark queries and golden answers (`geoktools/dev_queries.json`, `geoexpertqueries/dev_queries.json`), the golden workflows, the question templates and their pseudocode (`geoktools/templates/`), the judge and autorater prompts and rubric (`*prompt.txt`, `likert_scales.json`), the documentation (`*.md`) and `CITATION.bib`.

Excluded from both licences: the Google Maps Data described under "Data Attribution & Terms" above, and third-party data, which keep their own terms.

Unless required by applicable law or agreed to in writing, all software and materials distributed here under the Apache 2.0 or CC BY 4.0 licenses are distributed on an "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied. See the licenses for the specific language governing permissions and limitations under those licenses.

## 📄 Citation

See [`CITATION.bib`](CITATION.bib).

---

Eligibility for the [Google Open Source Software Vulnerability Rewards Program](https://bughunters.google.com/open-source-security) is determined by the [Google Open Source Software Vulnerability Reward Program Rules](https://bughunters.google.com/about/rules/open-source/google-open-source-software-vulnerability-reward-program-rules).

This is not an officially supported Google product.
