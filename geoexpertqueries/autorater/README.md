# GeoExpertQueries Workflow Autoraters (`Tool-Agnostic` & `Tool-Aware`)

This directory contains the LLM-as-a-Judge evaluation prompts and Likert-3 rating scales used in the Technical Report, plus a runner that lets you apply them with **any** judge model.

## Files

1. **[`tool_agnostic_autorater_prompt.txt`](tool_agnostic_autorater_prompt.txt)**:
   - **Primary benchmark rater** for comparing heterogeneous agents across different tool platforms.
   - Evaluates functional capability, methodological validity, and reasonable domain assumptions on underspecified queries without penalizing for specific tool brand names.
   - Executed `num_runs = 3` times per query and averaged.
2. **[`workflow_autorater_prompt.txt`](workflow_autorater_prompt.txt)**:
   - **Tool-aware rater**: also checks that the agent used the specialized tools it had (listed under `Available Tools`) instead of generic web search.
   - Executed `num_runs = 1` time per query by default, as in the report's harness.
   - Enforces strict critical penalty rules against defaulting to generic web search when specialized geospatial tools are available.
3. **[`likert_scales.json`](likert_scales.json)**:
   - Machine-readable definitions of `WORKFLOW_LIKERT3_SCALE` and `TOOL_AGNOSTIC_LIKERT3_SCALE` (`0 -> 0.0`, `1 -> 0.5`, `2 -> 1.0`).
4. **[`run_autorater.py`](run_autorater.py)** and **[`requirements.txt`](requirements.txt)**: the judge runner (see below).

Both prompts have the layout printed in the Technical Report's appendix: the rubric, then the inputs (`{{ model_prompt }}`, `{{ golden_plan }}`, `{{ candidate_workflow }}`), `Available Tools` (`{{ tool_manifest }}`), the rating scale, and the instruction to give the score (0, 1 or 2) on the last line.

## Running the judge

Prepare a JSON Lines file with one condensed trajectory per case:

```jsonl
{"query_id": "geoexpert_dev_000", "agent_execution_trace": "<tool calls, arguments, code, outputs, final answer>"}
```

**Gemini backend** (public Gemini API). The defaults reproduce the Technical Report settings: judge `gemini-3.8-flash`, temperature left at the model default (not set), `num_runs = 3` for the tool-agnostic prompt (1 for `--prompt workflow`), and a `Today is <date>.` header prepended to the prompt so that date-sensitive workflows are judged fairly:

```bash
pip install -r geoexpertqueries/autorater/requirements.txt    # google-genai
export GEMINI_API_KEY=...                                     # https://aistudio.google.com/apikey
python -m geoexpertqueries.autorater.run_autorater --traces traces.jsonl \
    [--prompt tool_agnostic|workflow] [--tool_manifest my_agent_tools.txt] [--model gemini-3.8-flash] \
    [--temperature <float>] [--num_runs N] [--no_date_header] [--output ratings.json]
```

**Any other model** — the runner writes the rendered prompt to your command's stdin and reads the judge's reply from stdout:

```bash
python -m geoexpertqueries.autorater.run_autorater --traces traces.jsonl \
    --judge command --judge_command "your-llm-cli --model your-model"
```

**Tool list.** `--tool_manifest` is a plain-text list of the evaluated agent's tools, e.g. one `- name(args): description` line per tool; it fills `Available Tools`. It is required with `--prompt workflow`. With the default prompt it is optional, and the section is left out when it is not given. The report's harness listed the tools of the agent it evaluated; that list is not released.

The runner fills the placeholders of the chosen prompt. It reads the judge's `"score"` from a JSON reply first, then tries a trailing score and finally a leading score (e.g. `Score: 2`). As of GeoExpertQueries v2.0.0 the JSON rule also applies when the entire reply is one triple-backtick block labelled `json` or left unlabelled. This keeps a number at the end of the explanation from replacing the rating. It normalises `0/1/2 → 0.0/0.5/1.0`, averages over `--num_runs`, and reports means overall, by `solvability` and by `domain_cluster`. A run whose reply has no parseable score counts as `0.0` (as in the report's harness) and is counted under `unparseable_runs`. A run whose judge call fails (API error, or the command exits non-zero) also counts as `0.0`, is counted under `errors`, and makes the runner exit with status 1. Cases missing from the input are scored `0.0` and counted under `missing`. The output JSON records the judge configuration (`judge_config`: model, temperature, prompt, runs, date header, tool list file) and every raw judge reply. Do not put API keys on the `--judge_command` line: it is saved in `judge_config`.

## Comparability note

LLM judges are not perfectly stable across models or model versions. When reporting numbers, state the judge model, temperature, prompt (`tool_agnostic` or `workflow`), `num_runs` and tool list — all of which are recorded in `judge_config` in the output. Results produced with a different judge than the one listed in [`docs/evaluation_protocol.md`](../../docs/evaluation_protocol.md) are valid for comparing agents against each other under that judge, but should not be compared numerically with the Technical Report figures.
