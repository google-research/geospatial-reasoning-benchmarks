# Provenance

This page records where each file in the repository comes from, and what the `GeoKTools` golden answers depend on.

## 1. Origin of the files

| File | Origin | Notes |
|---|---|---|
| `geoktools/dev_queries.json` | The development split of the `GeoKTools` evaluation set used in the Technical Report: 85 cases from 19 question templates, built programmatically (construction method: `geoktools/README.md`). | Each case has a public `query_id`, its `template_id` (the page in `geoktools/templates/`) and the `snapshot_date` of its golden answer (§3). |
| `geoktools/templates/*.md` | One specification per question template. | Question string, parameter space, reference pseudocode for the golden answer, and the data sources it reads. |
| `geoktools/scoring/scoring_functions.py` | The deterministic scoring module of the `GeoKTools` evaluation framework (10% tolerance, `1 − MAPE`, ROUGE‑L). | Uses the public `rouge-score` package. The Technical Report's `GeoKTools` numbers were produced with the LLM-judge protocol below; this module is the offline, model-free alternative. |
| `geoktools/scoring/run_scoring.py` | Command-line runner for `scoring_functions`. | Loads `dev_queries.json`, scores a JSONL file of agent answers, and reports overall / per-`K` accuracy with bootstrap confidence intervals. Needs only the standard library, `numpy` and `rouge-score`. |
| `geoktools/scoring/llm_judge_system_prompt.txt` | The system prompt of the LLM judge used for the Technical Report's `GeoKTools` numbers (also printed in the report appendix). | Verbatim. |
| `geoktools/scoring/run_llm_judge.py` | Implementation of the report's `GeoKTools` protocol. | Exact match (string- or JSON-equal) scores `1.0` without a model call. Otherwise the judge returns element-wise scores through a structured-output schema, and the case score is their mean. The user prompt template, schema and score rules are those of the report's judge. Backends: the public Gemini API via `google-genai` (default `gemini-3.8-flash`, temperature left at the model default, as in the report) or any external command. |
| `geoexpertqueries/dev_queries.json` | The development split of the `GeoExpertQueries` set: 25 of the 101 audited expert prompts, authored by three independent GIS experts and consensus-merged (see `geoexpertqueries/README.md`). | Audit fields included (`audit_verdict`, `solvability`, `verified_open_public_datasets`). Domain labels (`domain_cluster`) use the Technical Report's four domains and its per-query assignment. |
| `geoexpertqueries/autorater/*_prompt.txt`, `likert_scales.json` | The LLM-as-a-Judge prompts and Likert-3 rubric used for the Technical Report, as plain text. | Same layout as the prompt printed in the report's appendix. `Available Tools` is filled with the evaluated agent's tools (`--tool_manifest`); the report's harness listed the tools of the agent it evaluated (not released). |
| `geoexpertqueries/autorater/run_autorater.py` | Command-line judge runner. | Renders either prompt for each case, calls a judge model, parses the 0/1/2 rating, averages over `num_runs` (default 3 for the tool-agnostic prompt, 1 for the workflow prompt), and aggregates by solvability and domain. Backends: the public Gemini API (`GEMINI_API_KEY`) or any external command (`--judge command`). |
| `tests/` | Unit tests for the scoring and judge code. | Standard-library `unittest`, with stub judges: no network or API key. Includes the tests of the `GeoKTools` scoring module. |
| `docs/*.md`, all `README.md` files, `geoexpertqueries/domain_index.md` | Documentation of the benchmarks. | The "How the benchmark was built" sections of `geoktools/README.md` and `geoexpertqueries/README.md` summarise how the benchmarks were built. |
| `LICENSE`, `LICENSE-DATA` | Official licence texts: Apache License 2.0 (https://www.apache.org/licenses/LICENSE-2.0.txt) for source code, and CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/legalcode.txt) for the other materials. | Verbatim. The path-by-path mapping and the exclusions (Google Maps Data, third-party data) are in the top-level `README.md` ("License"). |

## 2. Google Maps Data

Google Maps Data was used to build 62 of the 85 `GeoKTools` cases. Some golden answers are, or are computed from, Google Maps Data obtained on or shortly before the case's `snapshot_date`:

- **POI display names** (8 cases, 13 answer blanks): the name of a point of interest, e.g. the farthest library in a ring.
- **POI counts and quantities computed from POI locations** (41 cases, including the 8 above): POI counts per region, ratios built on them, counts of points in an area, and distances to point locations.

In the other 21 cases, Google Maps Data only determines which place or region the answer is about (for example, the centre point of the named place in the 11 climate-buffer cases, whose climate values come from public Earth Engine datasets). Region names in the answers (counties, states, postal codes) come from public boundary tables or Data Commons. The top-level `README.md` ("Data Attribution & Terms") states the terms that apply to this content.

## 3. Snapshot date

The `GeoKTools` golden answers are a fixed snapshot. Each case's `snapshot_date` is the date its golden answer was computed.

## 4. Held-out test splits

The `210` `GeoKTools` and `76` `GeoExpertQueries` test queries are kept private to limit benchmark contamination. Their templates (72 for `GeoKTools`) are not documented here.

## 5. Versioning

- **GeoExpertQueries v2.0.0** — The autorater now reads the explicit rating in a complete fenced JSON reply before applying the text fallbacks. This can change scores when a judge wraps JSON in Markdown. The prompts, development cases and GeoKTools v1.0.0 are unchanged.
- **v1.0.0** — Initial release of both benchmarks, corresponding to the Technical Report.

Any future change to a golden answer or template will be released as a new version with a changelog entry in this file.
