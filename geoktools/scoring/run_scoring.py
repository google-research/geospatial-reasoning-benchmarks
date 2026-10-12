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

r"""Scores agent predictions on the GeoKTools dev split.

Usage (from the repository root):

  python -m geoktools.scoring.run_scoring \
      --predictions my_agent_outputs.jsonl \
      [--dev_set geoktools/dev_queries.json] \
      [--tolerance 0.10] [--n_boot 10000] [--seed 0] [--output results.json]

`--predictions` is a JSON Lines file with one object per case:

  {"query_id": "geoktools_dev_000", "response": "<the agent's final answer text>"}

The response may be free text; the scorer takes the span from the first `[` to
the last `]` and parses it as a JSON list (see
scoring_functions.score_structured_answer), so keep only one bracketed list in
the answer. Cases missing from the predictions file are scored 0.0 and reported
as "missing".

Outputs macro-average accuracy overall and per K-level, with 95% bootstrap
confidence intervals (seeded, so reruns are identical), and (optionally) a
per-case JSON.
Only the Python standard library, numpy and rouge-score are required.
"""

import argparse
import collections
import json
import sys

import numpy as np

from geoktools.scoring import scoring_functions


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


def score_dev_set(dev_set: dict, predictions: dict[str, str], tolerance: float,
                  n_boot: int) -> dict:
  """Scores every case and aggregates overall and per K-level."""
  per_case = []
  for case in dev_set['cases']:
    qid = case['query_id']
    response = predictions.get(qid)
    if response is None:
      score, status = 0.0, 'missing'
    else:
      try:
        score = scoring_functions.score_structured_answer(
            gold_response=case['golden_answer_raw'], response=response,
            tolerance_ratio=tolerance)
        status = 'scored'
      except ValueError as e:  # malformed gold; should not happen on a released set
        score, status = 0.0, f'error: {e}'
    per_case.append({'query_id': qid, 'k_level': case['k_level'],
                     'template_id': case['template_id'], 'score': float(score),
                     'status': status})

  def _agg(items):
    scores = [c['score'] for c in items]
    # Every case is scored (missing = 0.0), so no imputation and no smoothing
    # (the setting used for the Technical Report's structured-answer scores).
    _, (lo, hi) = scoring_functions.compute_confidence_intervals(
        scores, total_set_size=len(items), n_boot=n_boot, bayesian_smoothing=False)
    return {'n': len(items), 'accuracy': float(sum(scores) / len(scores)) if scores else 0.0,
            'ci95': [float(lo), float(hi)],
            'missing': sum(1 for c in items if c['status'] == 'missing')}

  by_k = collections.defaultdict(list)
  for c in per_case:
    by_k[c['k_level']].append(c)
  return {
      'benchmark': dev_set.get('benchmark'), 'version': dev_set.get('version'),
      'tolerance_ratio': tolerance,
      'overall': _agg(per_case),
      'by_k_level': {f'K={k}': _agg(v) for k, v in sorted(by_k.items())},
      'per_case': per_case,
  }


def main(argv=None):
  p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
  p.add_argument('--predictions', required=True, help='JSONL of {"query_id", "response"}')
  p.add_argument('--dev_set', default='geoktools/dev_queries.json')
  p.add_argument('--tolerance', type=float, default=0.10, help='relative numeric tolerance')
  p.add_argument('--n_boot', type=int, default=10000, help='bootstrap iterations for the CI')
  p.add_argument('--seed', type=int, default=0, help='random seed for the bootstrap CI')
  p.add_argument('--output', help='write full per-case results JSON here')
  args = p.parse_args(argv)
  if args.n_boot < 1:
    p.error('--n_boot must be >= 1')
  np.random.seed(args.seed)

  with open(args.dev_set, encoding='utf-8') as f:
    dev_set = json.load(f)
  results = score_dev_set(dev_set, _load_predictions(args.predictions), args.tolerance, args.n_boot)

  o = results['overall']
  print(f"{results['benchmark']} v{results['version']}  (tolerance={args.tolerance})")
  print(f"overall  n={o['n']:3d}  accuracy={o['accuracy']:.4f}  "
        f"95% CI=[{o['ci95'][0]:.4f}, {o['ci95'][1]:.4f}]  missing={o['missing']}")
  for k, a in results['by_k_level'].items():
    print(f"{k:8s} n={a['n']:3d}  accuracy={a['accuracy']:.4f}  "
          f"95% CI=[{a['ci95'][0]:.4f}, {a['ci95'][1]:.4f}]  missing={a['missing']}")
  if args.output:
    with open(args.output, 'w', encoding='utf-8') as f:
      json.dump(results, f, indent=2)
    print(f'per-case results written to {args.output}')
  return 0


if __name__ == '__main__':
  sys.exit(main())
