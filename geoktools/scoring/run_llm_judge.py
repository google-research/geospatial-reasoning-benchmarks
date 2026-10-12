# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

r"""Scores GeoKTools predictions with the Technical Report's LLM judge.

This is the protocol used for the GeoKTools numbers in the Technical Report: a
response that exactly matches the golden answer (string-equal after stripping,
or JSON-equal) scores 1.0 without calling a model; otherwise a "geospatial
expert" LLM judge compares the response with the golden answer element by
element and returns a continuous score in [0, 1] (arithmetic mean of the element
scores). Empty responses score 0.0.

Usage (from the repository root):

  export GEMINI_API_KEY=...          # https://aistudio.google.com/apikey
  python -m geoktools.scoring.run_llm_judge \
      --predictions my_agent_outputs.jsonl \
      [--model gemini-3.8-flash] [--seed 0] [--output judged.json]

  # or with any other LLM (rendered prompt on stdin, JSON reply on stdout):
  python -m geoktools.scoring.run_llm_judge --predictions ... \
      --judge command --judge_command "my_llm_cli"

`--predictions` has the same format as for run_scoring.py:
  {"query_id": "geoktools_dev_000", "response": "<the agent's final answer>"}

The judge must answer with a JSON object of the form
  {"reasoning": str, "answer_accuracy": "Accurate|Minor Noise|Very Wrong|Severely Inaccurate",
   "element_scores": [{"element_name": str, "element_score": float, "assessment": str}, ...],
   "overall_score": float}
With the Gemini backend this schema is enforced through structured output.
Judge failures (API or command errors, unparseable replies) score 0.0, are
counted under "errors", and make the runner exit with status 1.

For a fully offline, deterministic alternative see run_scoring.py (10% relative
tolerance + 1-MAPE partial credit + ROUGE-L). The two scorers agree on exact
matches and clear misses; they differ on near-misses, where the LLM judge
applies domain judgement instead of a fixed tolerance.
"""

import argparse
import collections
import json
import os
import re
import subprocess
import sys
import time

import numpy as np

from geoktools.scoring import scoring_functions

_HERE = os.path.dirname(os.path.abspath(__file__))
_SYSTEM_PROMPT_PATH = os.path.join(_HERE, 'llm_judge_system_prompt.txt')

USER_PROMPT_TEMPLATE = """Input Query:
{query}

Golden Ground Truth:
{golden_str}

Model Response:
{model_resp_str}

Please evaluate the Model Response against the Golden Ground Truth following the evaluation process, accuracy tiers, and essential domain rules. Provide your output in JSON format."""

ACCURACY_TIERS = ('Accurate', 'Minor Noise', 'Very Wrong', 'Severely Inaccurate')

# Field descriptions, bounds and required fields match the structured-output
# schema of the judge used for the Technical Report.
RESPONSE_SCHEMA = {
    'type': 'object',
    'properties': {
        'reasoning': {
            'type': 'string',
            'description': ('Step-by-step domain analysis comparing model response to golden'
                            ' ground truth. Include domain context, units, and gap.'),
        },
        'answer_accuracy': {
            'type': 'string', 'enum': list(ACCURACY_TIERS),
            'description': 'Accuracy classification tier.',
        },
        'element_scores': {
            'type': 'array',
            'description': ('Item-by-item breakdown of individual element scores for'
                            ' multi-part answers. Empty if single-part.'),
            'items': {
                'type': 'object',
                'properties': {
                    'element_name': {
                        'type': 'string',
                        'description': ("Name or index of the answer element (e.g. 'County',"
                                        " 'Population', 'Distance')."),
                    },
                    'element_score': {
                        'type': 'number', 'minimum': 0.0, 'maximum': 1.0,
                        'description': ('Continuous accuracy score in [0.0, 1.0] for this'
                                        ' specific element.'),
                    },
                    'assessment': {
                        'type': 'string',
                        'description': ('Brief domain assessment of error or alignment for'
                                        ' this element.'),
                    },
                },
                'required': ['element_name', 'element_score', 'assessment'],
            },
        },
        'overall_score': {
            'type': 'number', 'minimum': 0.0, 'maximum': 1.0,
            'description': ('Continuous accuracy score in [0.0, 1.0] proportionate to the'
                            ' domain gap.'),
        },
    },
    'required': ['reasoning', 'answer_accuracy'],
}


def is_exact_match(response: str, golden: str) -> bool:
  """String equality after stripping, or JSON equality."""
  r, g = response.strip(), golden.strip()
  if r == g:
    return True
  try:
    return json.loads(r) == json.loads(g)
  except (ValueError, json.JSONDecodeError):
    return False


def score_from_judge_output(data: dict) -> tuple[float, str]:
  """Mean of element scores if present, else overall_score; clamped to [0, 1]."""
  accuracy = data.get('answer_accuracy', 'Unknown')
  if accuracy not in ACCURACY_TIERS:
    accuracy = 'Unknown'
  nums = []
  for s in data.get('element_scores') or []:
    if isinstance(s, dict) and isinstance(s.get('element_score'), (int, float)):
      nums.append(float(s['element_score']))
    elif isinstance(s, (int, float)):
      nums.append(float(s))
  if nums:
    score = sum(nums) / len(nums)
  else:
    raw = data.get('overall_score')
    score = float(raw) if raw is not None else 0.0
  return max(0.0, min(1.0, score)), accuracy


_JSON_OBJECT = re.compile(r'\{.*\}', re.S)


def parse_json_reply(reply: str) -> dict:
  """Parses the judge reply; tolerates code fences / surrounding text."""
  try:
    return json.loads(reply)
  except (ValueError, json.JSONDecodeError):
    m = _JSON_OBJECT.search(reply)
    if not m:
      raise
    return json.loads(m.group(0))


class GeminiJudge:
  """Judge backed by the public Gemini API with structured JSON output."""

  def __init__(self, model: str, temperature: float | None):
    try:
      from google import genai  # pylint: disable=g-import-not-at-top
      from google.genai import types  # pylint: disable=g-import-not-at-top
    except ImportError as e:
      raise SystemExit('pip install google-genai  (or use --judge command)') from e
    api_key = os.environ.get('GEMINI_API_KEY') or os.environ.get('GOOGLE_API_KEY')
    if not api_key:
      raise SystemExit('Set GEMINI_API_KEY (https://aistudio.google.com/apikey).')
    self._client = genai.Client(api_key=api_key)
    self._model = model
    with open(_SYSTEM_PROMPT_PATH, encoding='utf-8') as f:
      system_prompt = f.read()
    cfg = dict(system_instruction=system_prompt, response_mime_type='application/json',
               response_schema=RESPONSE_SCHEMA)
    if temperature is not None:
      cfg['temperature'] = temperature
    self._config = types.GenerateContentConfig(**cfg)

  def __call__(self, user_prompt: str) -> str:
    attempts = 4
    for attempt in range(attempts):
      try:
        return self._client.models.generate_content(
            model=self._model, contents=user_prompt, config=self._config).text or ''
      except Exception as e:  # pylint: disable=broad-exception-caught
        if attempt == attempts - 1:
          raise RuntimeError(f'Gemini API failed {attempts} times: {e}') from e
        wait = 2 ** attempt
        print(f'  gemini error ({e}); retrying in {wait}s', file=sys.stderr)
        time.sleep(wait)
    raise AssertionError('unreachable')


class CommandJudge:
  """Judge backed by a shell command: system prompt + user prompt on stdin, JSON on stdout."""

  def __init__(self, command: str):
    self._command = command
    with open(_SYSTEM_PROMPT_PATH, encoding='utf-8') as f:
      self._system_prompt = f.read()

  def __call__(self, user_prompt: str) -> str:
    full = self._system_prompt + '\n\n' + user_prompt
    # shell=True runs the user's own command line; the prompt goes via stdin.
    proc = subprocess.run(self._command, input=full, capture_output=True, text=True,
                          encoding='utf-8', shell=True, check=False)
    if proc.returncode != 0:
      raise RuntimeError(f'judge command exited with status {proc.returncode}: '
                         f'{proc.stderr.strip()[:500]}')
    return proc.stdout


def judge_dev_set(dev_set: dict, predictions: dict[str, str], judge, judge_config: dict,
                  n_boot: int = 10000) -> dict:
  """Scores every case with exact-match fast path, else the LLM judge."""
  per_case = []
  for case in dev_set['cases']:
    qid = case['query_id']
    golden = case['golden_answer_raw']
    response = predictions.get(qid)
    rec = {'query_id': qid, 'k_level': case['k_level'], 'template_id': case['template_id']}
    if response is None:
      rec.update(score=0.0, status='missing', accuracy='Severely Inaccurate')
    elif not response.strip():
      rec.update(score=0.0, status='empty', accuracy='Severely Inaccurate')
    elif is_exact_match(response, golden):
      rec.update(score=1.0, status='exact_match', accuracy='Accurate')
    else:
      prompt = USER_PROMPT_TEMPLATE.format(query=case['query'], golden_str=golden,
                                           model_resp_str=response)
      try:
        data = parse_json_reply(judge(prompt))
        score, accuracy = score_from_judge_output(data)
        rec.update(score=score, status='judged', accuracy=accuracy,
                   reasoning=data.get('reasoning', ''),
                   element_scores=data.get('element_scores', []))
      except Exception as e:  # pylint: disable=broad-exception-caught
        rec.update(score=0.0, status='error', error=str(e), accuracy='Error')
    per_case.append(rec)
    print(f"{qid}: {rec['score']:.3f}  ({rec['status']})")

  def _agg(items):
    scores = [c['score'] for c in items]
    # Every case is scored (missing = 0.0), so no imputation and no smoothing.
    _, (lo, hi) = scoring_functions.compute_confidence_intervals(
        scores, total_set_size=len(items), n_boot=n_boot, bayesian_smoothing=False)
    return {'n': len(items),
            'mean_score': float(sum(scores) / len(scores)) if scores else 0.0,
            'ci95': [float(lo), float(hi)],
            'exact_match': sum(c['status'] == 'exact_match' for c in items),
            'judged': sum(c['status'] == 'judged' for c in items),
            'missing': sum(c['status'] == 'missing' for c in items),
            'errors': sum(c['status'] == 'error' for c in items)}

  by_k = collections.defaultdict(list)
  for c in per_case:
    by_k[c['k_level']].append(c)
  return {'benchmark': dev_set.get('benchmark'), 'version': dev_set.get('version'),
          'protocol': 'exact_match_else_llm_judge', 'judge_config': judge_config,
          'overall': _agg(per_case),
          'by_k_level': {f'K={k}': _agg(v) for k, v in sorted(by_k.items())},
          'per_case': per_case}


def _load_predictions(path: str) -> dict[str, str]:
  """Reads a JSONL file of {"query_id", "response"} objects."""
  preds = {}
  with open(path, encoding='utf-8') as f:
    for line_no, line in enumerate(f, 1):
      line = line.strip()
      if not line:
        continue
      try:
        obj = json.loads(line)
        qid = obj['query_id']
      except (json.JSONDecodeError, KeyError, TypeError) as e:
        raise ValueError(f'{path}:{line_no}: expected {{"query_id", "response"}}: {e}') from e
      response = obj.get('response', '') or ''
      if not isinstance(response, str):
        response = json.dumps(response)  # e.g. the answer list given as JSON
      if qid in preds:
        print(f'warning: {path}:{line_no}: duplicate query_id {qid}; keeping the last one',
              file=sys.stderr)
      preds[qid] = response
  return preds


def main(argv=None):
  p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
  p.add_argument('--predictions', required=True, help='JSONL of {"query_id", "response"}')
  p.add_argument('--dev_set', default='geoktools/dev_queries.json')
  p.add_argument('--judge', choices=['gemini', 'command'], default='gemini')
  p.add_argument('--model', default='gemini-3.8-flash', help='Gemini model (judge=gemini)')
  p.add_argument('--temperature', type=float, default=None,
                 help='omit to use the model default, as the Technical Report did')
  p.add_argument('--judge_command', help='shell command for judge=command')
  p.add_argument('--n_boot', type=int, default=10000, help='bootstrap iterations for the CI')
  p.add_argument('--seed', type=int, default=0, help='random seed for the bootstrap CI')
  p.add_argument('--output', help='write per-case results (with judge reasoning) here')
  args = p.parse_args(argv)
  if args.n_boot < 1:
    p.error('--n_boot must be >= 1')
  np.random.seed(args.seed)

  with open(args.dev_set, encoding='utf-8') as f:
    dev_set = json.load(f)
  if args.judge == 'gemini':
    judge = GeminiJudge(args.model, args.temperature)
  else:
    if not args.judge_command:
      p.error('--judge_command is required with --judge command')
    judge = CommandJudge(args.judge_command)
  judge_config = {'judge': args.judge,
                  'model': args.model if args.judge == 'gemini' else None,
                  'temperature': args.temperature if args.judge == 'gemini' else None,
                  'judge_command': args.judge_command if args.judge == 'command' else None}

  results = judge_dev_set(dev_set, _load_predictions(args.predictions), judge, judge_config,
                          n_boot=args.n_boot)
  o = results['overall']
  print(f"\n{results['benchmark']} v{results['version']}  protocol=exact-match-else-LLM-judge")
  print(f"overall  n={o['n']:3d}  mean={o['mean_score']:.4f}  "
        f"95% CI [{o['ci95'][0]:.4f}, {o['ci95'][1]:.4f}]  exact={o['exact_match']}  "
        f"judged={o['judged']}  missing={o['missing']}  errors={o['errors']}")
  for k, a in results['by_k_level'].items():
    print(f"{k:8s} n={a['n']:3d}  mean={a['mean_score']:.4f}  "
          f"95% CI [{a['ci95'][0]:.4f}, {a['ci95'][1]:.4f}]  exact={a['exact_match']}  judged={a['judged']}")
  if args.output:
    with open(args.output, 'w', encoding='utf-8') as f:
      json.dump(results, f, indent=2)
    print(f'results written to {args.output}')
  if o['errors']:
    print(f"{o['errors']} case(s) failed in the judge and were scored 0.0; "
          'see the per-case "error" field.', file=sys.stderr)
    return 1
  return 0


if __name__ == '__main__':
  sys.exit(main())
