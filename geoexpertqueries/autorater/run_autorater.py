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

r"""Runs the GeoExpertQueries LLM-as-a-judge autorater on agent traces.

Usage (from the repository root):

  export GEMINI_API_KEY=...          # https://aistudio.google.com/apikey
  python -m geoexpertqueries.autorater.run_autorater \
      --traces my_agent_traces.jsonl \
      [--prompt tool_agnostic|workflow] [--tool_manifest my_agent_tools.txt] \
      [--model gemini-3.8-flash] [--num_runs N] [--output ratings.json]

`--traces` is a JSON Lines file with one object per case:

  {"query_id": "geoexpert_dev_000",
   "agent_execution_trace": "<condensed trace: tool calls, code, outputs, final answer>"}

`--tool_manifest` is a plain-text list of the evaluated agent's tools, e.g. one
"- name(args): description" line per tool. It fills the prompt's "Available
Tools" section. It is required with `--prompt workflow`; with the default
prompt it is optional, and the section is left out when it is not given.

The judge prompt is rendered by substituting `{{ model_prompt }}`,
`{{ golden_plan }}`, `{{ candidate_workflow }}` and `{{ tool_manifest }}` in the
chosen prompt file, which asks the judge for its rating (0, 1 or 2) on the last
line of its reply. Ratings are mapped 0 -> 0.0, 1 -> 0.5, 2 -> 1.0 and averaged
over `--num_runs` (default 3 for the tool-agnostic prompt, 1 for the workflow
prompt, as in the report's harness). As there, a run whose reply has no
parseable rating counts as 0.0. A run whose judge call fails also counts as
0.0, is reported under "errors", and makes the runner exit with status 1.

Judge backends
  * gemini (default): Google Gemini via the public `google-genai` SDK
    (`pip install google-genai`), authenticated with GEMINI_API_KEY.
  * command: any external LLM. `--judge_command "<shell command>"` receives the
    rendered prompt on stdin and must print the judge's reply on stdout. This
    makes the benchmark usable with any model provider.

The Technical Report numbers used the tool-agnostic prompt, Gemini 3.8 Flash at
the model's default temperature, num_runs=3. As in the report's harness, a short
"Today is <date>" header is prepended to the prompt (disable with
--no_date_header).
"""

import argparse
import datetime
import json
import os
import re
import statistics
import subprocess
import sys
import time

_HERE = os.path.dirname(os.path.abspath(__file__))
_PROMPTS = {
    'tool_agnostic': os.path.join(_HERE, 'tool_agnostic_autorater_prompt.txt'),
    'workflow': os.path.join(_HERE, 'workflow_autorater_prompt.txt'),
}
_PLACEHOLDER = re.compile(
    r'\{\{\s*(model_prompt|golden_plan|candidate_workflow|tool_manifest)\s*\}\}')
# The "Available Tools:" header and its placeholder, dropped when no tool list is given.
_TOOLS_SECTION = re.compile(r'\n*Available Tools:[ \t]*\n*\{\{\s*tool_manifest\s*\}\}')
_NORMALIZED = {0: 0.0, 1: 0.5, 2: 1.0}
_DEFAULT_NUM_RUNS = {'tool_agnostic': 3, 'workflow': 1}
# Only unwrap a single JSON block that fills the entire reply.
_JSON_FENCE = re.compile(
    r'```[ \t]*(?:json[ \t]*)?(?:\r\n?|\n)(.*?)(?:\r\n?|\n)[ \t]*```',
    re.IGNORECASE | re.DOTALL)
# Same fallbacks as the report's harness: a trailing score, or a leading one
# ("Score: 2", or a bare number on the first line).
_END_SCORE = re.compile(r'(?<![\w./])([012])(?:\.0)?[\s."\'}\])`]*$')
_START_SCORES = (
    re.compile(r'^[(\[`"\']*(?:scores?|ratings?)\s*[:=-]?\s*([012])(?:\.0)?\b(?!\.\d|\s*/)',
               re.IGNORECASE),
    re.compile(r'^[(\[`"\']*([012])(?:\.0)?[ \t."\'}\])`]*(?:\r?\n|$)'),
)


_DATE_HEADER = ('Today is {date}. Even though this might seem to be in the future for you, '
                'keep in mind you are doing inference well past your training date.\n\n')


def render_prompt(template: str, case: dict, trace: str, date_header: bool = True,
                  tool_manifest: str | None = None) -> str:
  """Fills the prompt placeholders and optionally prepends the date header.

  Without a `tool_manifest`, the "Available Tools" section is left out.
  """
  if not tool_manifest:
    template = _TOOLS_SECTION.sub('', template)
  values = {'model_prompt': case['query'], 'golden_plan': case['golden_workflow_raw'],
            'candidate_workflow': trace, 'tool_manifest': tool_manifest or ''}
  body = _PLACEHOLDER.sub(lambda m: values[m.group(1)], template)
  if date_header:
    body = _DATE_HEADER.format(date=datetime.date.today()) + body
  return body


def parse_score(reply: str) -> int | None:
  """Returns the integer rating (0, 1 or 2) from the judge reply, or None.

  Use a JSON object's score (plain or fenced), else a trailing score, else a
  leading one.
  """
  text = reply.strip()
  fence = _JSON_FENCE.fullmatch(text)
  try:
    data = json.loads(fence.group(1) if fence else text)
  except ValueError:
    data = None
  if isinstance(data, dict):
    for key in ('score', 'rating', 'Score', 'Rating'):
      if key in data:
        try:
          val = float(data[key])
        except (TypeError, ValueError, OverflowError):
          break
        if val in (0, 1, 2):
          return int(val)
  clean = text.replace('*', '').strip()
  m = _END_SCORE.search(clean)
  if m:
    return int(m.group(1))
  for pattern in _START_SCORES:
    m = pattern.match(clean)
    if m:
      return int(m.group(1))
  return None


class GeminiJudge:
  """Judge backed by the public Gemini API (google-genai SDK)."""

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
    self._config = (types.GenerateContentConfig(temperature=temperature)
                    if temperature is not None else None)

  def __call__(self, prompt: str) -> str:
    attempts = 5
    for attempt in range(attempts):
      try:
        return self._client.models.generate_content(
            model=self._model, contents=prompt, config=self._config).text or ''
      except Exception as e:  # pylint: disable=broad-exception-caught
        if attempt == attempts - 1:
          raise RuntimeError(f'Gemini API failed {attempts} times: {e}') from e
        wait = 2 ** attempt
        print(f'  gemini error ({e}); retrying in {wait}s', file=sys.stderr)
        time.sleep(wait)
    raise AssertionError('unreachable')


class CommandJudge:
  """Judge backed by an arbitrary shell command (prompt on stdin, reply on stdout)."""

  def __init__(self, command: str):
    self._command = command

  def __call__(self, prompt: str) -> str:
    # shell=True runs the user's own command line; the prompt goes via stdin.
    proc = subprocess.run(self._command, input=prompt, capture_output=True, text=True,
                          encoding='utf-8', shell=True, check=False)
    if proc.returncode != 0:
      raise RuntimeError(f'judge command exited with status {proc.returncode}: '
                         f'{proc.stderr.strip()[:500]}')
    return proc.stdout


def rate_dev_set(dev_set: dict, traces: dict[str, str], judge, template: str,
                 num_runs: int, judge_config: dict | None = None,
                 date_header: bool = True, tool_manifest: str | None = None) -> dict:
  """Rates every case `num_runs` times and aggregates."""
  per_case = []
  for case in dev_set['cases']:
    qid = case['query_id']
    trace = traces.get(qid)
    if trace is None:
      per_case.append({'query_id': qid, 'domain_cluster': case.get('domain_cluster'),
                       'solvability': case.get('solvability'),
                       'status': 'missing', 'score': 0.0, 'runs': []})
      continue
    prompt = render_prompt(template, case, trace, date_header, tool_manifest)
    runs = []
    for _ in range(num_runs):
      try:
        reply = judge(prompt)
      except Exception as e:  # pylint: disable=broad-exception-caught
        print(f'  {qid}: judge error ({e})', file=sys.stderr)
        runs.append({'rating': None, 'normalized': 0.0, 'reply': None, 'error': str(e)})
        continue
      rating = parse_score(reply)
      # As in the report's harness, a run without a parseable rating counts as 0.0.
      runs.append({'rating': rating, 'normalized': _NORMALIZED.get(rating, 0.0),
                   'reply': reply})
    if any('error' in r for r in runs):
      status = 'error'
    elif any(r['rating'] is not None for r in runs):
      status = 'rated'
    else:
      status = 'unparseable'
    per_case.append({
        'query_id': qid, 'domain_cluster': case.get('domain_cluster'),
        'solvability': case.get('solvability'), 'status': status,
        'score': statistics.fmean(r['normalized'] for r in runs), 'runs': runs})
    print(f'{qid}: {per_case[-1]["score"]:.2f}  ({[r["rating"] for r in runs]})')

  def _mean(items):
    return statistics.fmean(c['score'] for c in items) if items else 0.0

  by_cluster, by_solv = {}, {}
  for c in per_case:
    by_cluster.setdefault(c.get('domain_cluster'), []).append(c)
    by_solv.setdefault(c.get('solvability'), []).append(c)
  return {
      'benchmark': dev_set.get('benchmark'), 'version': dev_set.get('version'),
      'num_runs': num_runs,
      'judge_config': judge_config or {},
      'overall': {'n': len(per_case), 'mean_score': _mean(per_case),
                  'missing': sum(c['status'] == 'missing' for c in per_case),
                  'unparseable': sum(c['status'] == 'unparseable' for c in per_case),
                  'unparseable_runs': sum(r['rating'] is None and 'error' not in r
                                          for c in per_case for r in c['runs']),
                  'errors': sum(c['status'] == 'error' for c in per_case)},
      'by_domain_cluster': {str(k): {'n': len(v), 'mean_score': _mean(v)} for k, v in by_cluster.items()},
      'by_solvability': {str(k): {'n': len(v), 'mean_score': _mean(v)} for k, v in by_solv.items()},
      'per_case': per_case,
  }


def _load_traces(path: str) -> dict[str, str]:
  """Reads a JSONL file of {"query_id", "agent_execution_trace"} objects."""
  traces = {}
  with open(path, encoding='utf-8') as f:
    for line_no, line in enumerate(f, 1):
      line = line.strip()
      if not line:
        continue
      try:
        obj = json.loads(line)
        qid, trace = obj['query_id'], obj['agent_execution_trace']
      except (json.JSONDecodeError, KeyError, TypeError) as e:
        raise ValueError(f'{path}:{line_no}: expected '
                         f'{{"query_id", "agent_execution_trace"}}: {e}') from e
      if not isinstance(trace, str):
        trace = json.dumps(trace, indent=1)
      if qid in traces:
        print(f'warning: {path}:{line_no}: duplicate query_id {qid}; keeping the last one',
              file=sys.stderr)
      traces[qid] = trace
  return traces


def main(argv=None):
  """Command-line entry point."""
  p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
  p.add_argument('--traces', required=True, help='JSONL of {"query_id", "agent_execution_trace"}')
  p.add_argument('--dev_set', default='geoexpertqueries/dev_queries.json')
  p.add_argument('--prompt', choices=sorted(_PROMPTS), default='tool_agnostic')
  p.add_argument('--judge', choices=['gemini', 'command'], default='gemini')
  p.add_argument('--model', default='gemini-3.8-flash', help='Gemini model name (judge=gemini)')
  p.add_argument('--temperature', type=float, default=None,
                 help='omit to use the model default, as the Technical Report did')
  p.add_argument('--no_date_header', action='store_true',
                 help='do not prepend the "Today is <date>" header')
  p.add_argument('--judge_command', help='shell command for judge=command')
  p.add_argument('--tool_manifest',
                 help='text file listing the evaluated agent\'s tools, for the prompt\'s '
                      '"Available Tools" section (required with --prompt workflow)')
  p.add_argument('--num_runs', type=int, default=None,
                 help='judge calls per case (default: 3 for tool_agnostic, 1 for workflow)')
  p.add_argument('--output', help='write per-case ratings and raw judge replies here')
  args = p.parse_args(argv)
  if args.num_runs is None:
    args.num_runs = _DEFAULT_NUM_RUNS[args.prompt]
  if args.num_runs < 1:
    p.error('--num_runs must be >= 1')
  if args.prompt == 'workflow' and not args.tool_manifest:
    p.error('--tool_manifest is required with --prompt workflow')
  tool_manifest = None
  if args.tool_manifest:
    with open(args.tool_manifest, encoding='utf-8') as f:
      tool_manifest = f.read().strip()
    if not tool_manifest:
      p.error(f'--tool_manifest {args.tool_manifest} is empty')

  with open(args.dev_set, encoding='utf-8') as f:
    dev_set = json.load(f)
  traces = _load_traces(args.traces)
  with open(_PROMPTS[args.prompt], encoding='utf-8') as f:
    template = f.read()

  if args.judge == 'gemini':
    judge = GeminiJudge(args.model, args.temperature)
  else:
    if not args.judge_command:
      p.error('--judge_command is required with --judge command')
    judge = CommandJudge(args.judge_command)

  judge_config = {'judge': args.judge, 'prompt': args.prompt, 'num_runs': args.num_runs,
                  'model': args.model if args.judge == 'gemini' else None,
                  'temperature': args.temperature if args.judge == 'gemini' else None,
                  'judge_command': args.judge_command if args.judge == 'command' else None}
  judge_config['date_header'] = not args.no_date_header
  judge_config['tool_manifest'] = args.tool_manifest
  results = rate_dev_set(dev_set, traces, judge, template, args.num_runs, judge_config,
                         date_header=not args.no_date_header, tool_manifest=tool_manifest)
  o = results['overall']
  print(f"\n{results['benchmark']} v{results['version']}  prompt={args.prompt}  runs={args.num_runs}")
  print(f"overall n={o['n']}  mean={o['mean_score']:.4f}  missing={o['missing']}  "
        f"unparseable_runs={o['unparseable_runs']}  errors={o['errors']}")
  for k, v in results['by_solvability'].items():
    print(f"  solvability={k:24s} n={v['n']:3d}  mean={v['mean_score']:.4f}")
  for k, v in results['by_domain_cluster'].items():
    print(f"  cluster={k:40s} n={v['n']:3d}  mean={v['mean_score']:.4f}")
  if args.output:
    with open(args.output, 'w', encoding='utf-8') as f:
      json.dump(results, f, indent=2)
    print(f'ratings written to {args.output}')
  if o['errors']:
    print(f"{o['errors']} case(s) had judge errors (those runs scored 0.0); "
          'see the per-run "error" field.', file=sys.stderr)
    return 1
  return 0


if __name__ == '__main__':
  sys.exit(main())
