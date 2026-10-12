# GeoKTools Scoring

`GeoKTools` questions instruct the evaluated agent to output its final answer as a bracketed JSON list corresponding to the `__` blanks in the prompt (e.g., `["Conecuh County", 0]` for `geoktools_dev_075`).

Two scorers are provided. **(a)** is the protocol used for the Technical Report; **(b)** is an offline, fully deterministic alternative. Always state which one you used.

## Files

| File | Purpose |
|---|---|
| `run_llm_judge.py` | **(a) Report protocol.** Exact match → `1.0` without a judge; otherwise element-wise LLM-as-a-Judge (Gemini API via `google-genai`, or any LLM via a shell command). Reports accuracy overall and per `K` with bootstrap confidence intervals. |
| `llm_judge_system_prompt.txt` | The system prompt given to the judge (verbatim; also reproduced in the report appendix). |
| `scoring_functions.py` | **(b) Deterministic scorer** library (`10%` tolerance, `1 − MAPE` partial credit, ROUGE‑L for strings). Imports the public `rouge-score` package. |
| `run_scoring.py` | Command-line runner for (b): scores a JSON Lines file of agent answers against `geoktools/dev_queries.json`, no network access, no API keys. |
| `requirements.txt` | `numpy`, `rouge-score`. The LLM judge additionally needs `google-genai` (see `geoexpertqueries/autorater/requirements.txt`) when using the Gemini backend. |

Both runners read `--predictions`, one JSON object per line, `{"query_id": "...", "response": "..."}`. `run_llm_judge.py` uses the response as given, as in the report: it goes to the exact-match check and, failing that, to the judge unchanged, so save just the agent's final JSON list. `run_scoring.py` also accepts free text: it takes the span from the first `[` to the last `]` and parses it as a JSON list, so the text should contain only one bracketed list. A `response` given as a JSON array instead of a string is serialised first. Cases absent from the file are scored `0.0` and counted under `missing`. `--output` writes per-case scores (with `k_level`, `template_id`, and — for the judge — its `reasoning`, `element_scores` and `judge_config`) plus the aggregates to JSON.

## (a) Report protocol: exact match, else LLM judge

```bash
pip install -r geoktools/scoring/requirements.txt -r geoexpertqueries/autorater/requirements.txt
export GEMINI_API_KEY=…            # https://aistudio.google.com/apikey
python -m geoktools.scoring.run_llm_judge \
    --predictions my_agent_outputs.jsonl \
    [--model gemini-3.8-flash] [--temperature <float>] [--judge gemini|command] [--judge_command "…"] \
    [--dev_set geoktools/dev_queries.json] [--n_boot 10000] [--seed 0] [--output results.json]
```

1. **Exact-match fast path.** If the response equals the reference after whitespace stripping, or parses to the same JSON value, the case scores `1.0` and the judge is not called (in our runs roughly two-thirds of correct answers are caught here).
2. **LLM judge.** Otherwise the judge receives the system prompt, the question, the reference list and the agent's response, and returns a structured rating `{reasoning, answer_accuracy, element_scores: [...], overall_score}`. The case score is the mean of `element_scores` (falling back to `overall_score`), clamped to `[0, 1]`. The prompt asks the judge to scale credit with the size of the error in domain units; there is no fixed tolerance.
   If a judge call fails (API error, unparseable reply, or the command exits non-zero) the case scores `0.0`, is counted under `errors`, and the runner exits with status 1 so that failed runs are not mistaken for agent errors.
3. **Settings used for the report:** model `gemini-3.8-flash`, temperature left at the model default (not set), one judge call per case. These are the runner defaults and are recorded under `judge_config` in the output.

`--judge command` pipes the rendered prompt to `--judge_command` on stdin and expects the JSON rating on stdout, so any model can be used. Judge scores obtained through the public Gemini API may differ slightly from those in the report.

## (b) Deterministic scorer

```bash
pip install -r geoktools/scoring/requirements.txt
python -m geoktools.scoring.run_scoring \
    --predictions my_agent_outputs.jsonl \
    [--dev_set geoktools/dev_queries.json] [--tolerance 0.10] [--n_boot 10000] [--seed 0] [--output results.json]
```

### Scoring Algorithm (`score_structured_answer`)
1. **JSON List Extraction**: Extracts the bracketed list `[...]` (first `[` to last `]`) from the candidate response and compares element-by-element against the golden JSON list. Length mismatches penalize missing/extra elements with `0.0`.
2. **Numeric Elements (`_score_numeric`)**:
   - Default relative tolerance: `tolerance_ratio = 0.10` (`10%`).
   - If `|result - gold| <= 0.10 * |gold|`, the element receives a full score of **`1.0`**.
   - Otherwise, partial credit decays linearly with Mean Absolute Percentage Error (MAPE):
     `score = max(1.0 − |result − gold| / |gold|, 0.0)`
3. **String Elements (`_score_strings`)**:
   - Normalizes administrative suffixes (`county`, `parish`, `city of`, etc.) and computes the **ROUGE-L F1 score** (`rouge_scorer.RougeScorer(['rougeL'])`).

## Confidence intervals (`compute_confidence_intervals`)

Both runners report a 95% percentile bootstrap interval over the per-case scores (`n_boot` resamples). Every case is scored (missing cases count as `0.0`), so no imputation or smoothing is applied (`bayesian_smoothing=False`, as for the report's structured-answer scores). The bootstrap is seeded (`--seed`, default `0`), so reruns give identical intervals.
