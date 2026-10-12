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

"""Tests for the GeoKTools runners (run_scoring, run_llm_judge).

No network and no API key: the LLM judge is replaced by stubs.
"""

import contextlib
import io
import json
import os
import pathlib
import sys
import tempfile
import unittest

import numpy as np

from geoktools.scoring import run_llm_judge
from geoktools.scoring import run_scoring

_ROOT = pathlib.Path(__file__).resolve().parent.parent
_DEV_SET = _ROOT / 'geoktools' / 'dev_queries.json'


def _load_dev_set() -> dict:
  with open(_DEV_SET, encoding='utf-8') as f:
    return json.load(f)


def _write_jsonl(path: str, rows) -> None:
  with open(path, 'w', encoding='utf-8') as f:
    for row in rows:
      f.write(json.dumps(row) + '\n')


class _StubJudge:
  """Records prompts; returns a fixed reply or raises a fixed error."""

  def __init__(self, reply: str = '', error: Exception | None = None):
    self.reply = reply
    self.error = error
    self.prompts = []

  def __call__(self, prompt: str) -> str:
    self.prompts.append(prompt)
    if self.error is not None:
      raise self.error
    return self.reply


class RunScoringTest(unittest.TestCase):

  @classmethod
  def setUpClass(cls):
    super().setUpClass()
    cls.dev_set = _load_dev_set()

  def setUp(self):
    super().setUp()
    np.random.seed(0)

  def test_goldens_score_one_overall_and_per_k(self):
    preds = {c['query_id']: c['golden_answer_raw'] for c in self.dev_set['cases']}
    results = run_scoring.score_dev_set(self.dev_set, preds, tolerance=0.10, n_boot=200)
    self.assertEqual(results['overall']['n'], 85)
    self.assertAlmostEqual(results['overall']['accuracy'], 1.0)
    self.assertEqual(sorted(results['by_k_level']), ['K=1', 'K=2', 'K=3', 'K=4'])
    for k, agg in results['by_k_level'].items():
      with self.subTest(k):
        self.assertAlmostEqual(agg['accuracy'], 1.0)
        self.assertEqual(agg['ci95'], [1.0, 1.0])

  def test_missing_case_scores_zero_and_is_counted(self):
    cases = self.dev_set['cases']
    preds = {c['query_id']: c['golden_answer_raw'] for c in cases[1:]}
    results = run_scoring.score_dev_set(self.dev_set, preds, tolerance=0.10, n_boot=200)
    self.assertEqual(results['overall']['missing'], 1)
    self.assertAlmostEqual(results['overall']['accuracy'], (len(cases) - 1) / len(cases))
    first = results['per_case'][0]
    self.assertEqual((first['status'], first['score']), ('missing', 0.0))

  def test_free_text_around_the_answer_list(self):
    case = self.dev_set['cases'][0]
    preds = {case['query_id']: f'After checking the data: {case["golden_answer_raw"]}.'}
    results = run_scoring.score_dev_set({'cases': [case]}, preds, tolerance=0.10, n_boot=10)
    self.assertAlmostEqual(results['per_case'][0]['score'], 1.0)

  def test_main_writes_results(self):
    with tempfile.TemporaryDirectory() as tmp:
      preds = os.path.join(tmp, 'answers.jsonl')
      out = os.path.join(tmp, 'results.json')
      _write_jsonl(preds, ({'query_id': c['query_id'], 'response': c['golden_answer_raw']}
                           for c in self.dev_set['cases']))
      with contextlib.redirect_stdout(io.StringIO()):
        rc = run_scoring.main(['--predictions', preds, '--dev_set', str(_DEV_SET),
                               '--n_boot', '100', '--output', out])
      self.assertEqual(rc, 0)
      with open(out, encoding='utf-8') as f:
        self.assertAlmostEqual(json.load(f)['overall']['accuracy'], 1.0)


class RunLlmJudgeTest(unittest.TestCase):

  @classmethod
  def setUpClass(cls):
    super().setUpClass()
    cls.dev_set = _load_dev_set()
    cls.case = cls.dev_set['cases'][0]

  def setUp(self):
    super().setUp()
    np.random.seed(0)

  def _judge_one(self, response: str, judge) -> dict:
    with contextlib.redirect_stdout(io.StringIO()):
      results = run_llm_judge.judge_dev_set(
          {'cases': [self.case]}, {self.case['query_id']: response}, judge, {}, n_boot=10)
    return results['per_case'][0]

  def test_is_exact_match(self):
    self.assertTrue(run_llm_judge.is_exact_match(' [1, "a"] ', '[1, "a"]'))
    self.assertTrue(run_llm_judge.is_exact_match('[1.0,"a"]', '[1, "a"]'))
    self.assertFalse(run_llm_judge.is_exact_match('[2]', '[1]'))
    self.assertFalse(run_llm_judge.is_exact_match('about 1', '[1]'))

  def test_exact_matches_never_call_the_judge(self):
    judge = _StubJudge(reply='{}')
    preds = {c['query_id']: c['golden_answer_raw'] for c in self.dev_set['cases']}
    with contextlib.redirect_stdout(io.StringIO()):
      results = run_llm_judge.judge_dev_set(self.dev_set, preds, judge, {}, n_boot=100)
    self.assertEqual(judge.prompts, [])
    self.assertAlmostEqual(results['overall']['mean_score'], 1.0)
    self.assertEqual(results['overall']['exact_match'], 85)

  def test_judge_prompt(self):
    judge = _StubJudge(reply='{"answer_accuracy": "Accurate", "overall_score": 1.0}')
    self._judge_one('[-70.0]', judge)
    self.assertEqual(judge.prompts, [run_llm_judge.USER_PROMPT_TEMPLATE.format(
        query=self.case['query'], golden_str=self.case['golden_answer_raw'],
        model_resp_str='[-70.0]')])

  def test_judge_replies_are_parsed_and_clamped(self):
    replies = (
        # Element scores take precedence over overall_score.
        ('{"reasoning": "r", "answer_accuracy": "Minor Noise", "overall_score": 0.1,'
         ' "element_scores": [{"element_name": "x", "element_score": 0.8, "assessment": "a"}]}',
         0.8, 'Minor Noise'),
        # Code fences are tolerated; scores are clamped to [0, 1].
        ('```json\n{"answer_accuracy": "Accurate", "overall_score": 1.7}\n```', 1.0, 'Accurate'),
        ('{"answer_accuracy": "Not a tier", "overall_score": -0.2}', 0.0, 'Unknown'),
    )
    for reply, score, accuracy in replies:
      with self.subTest(reply=reply):
        rec = self._judge_one('[-70.0]', _StubJudge(reply=reply))
        self.assertEqual(rec['status'], 'judged')
        self.assertAlmostEqual(rec['score'], score)
        self.assertEqual(rec['accuracy'], accuracy)

  def test_empty_and_missing_responses_score_zero_without_judge(self):
    judge = _StubJudge(reply='{}')
    cases = self.dev_set['cases'][:2]
    with contextlib.redirect_stdout(io.StringIO()):
      results = run_llm_judge.judge_dev_set(
          {'cases': cases}, {cases[0]['query_id']: '   '}, judge, {}, n_boot=10)
    self.assertEqual([c['status'] for c in results['per_case']], ['empty', 'missing'])
    self.assertEqual([c['score'] for c in results['per_case']], [0.0, 0.0])
    self.assertEqual(judge.prompts, [])

  def test_judge_failures_are_errors(self):
    for judge in (_StubJudge(error=RuntimeError('boom')), _StubJudge(reply='not json')):
      with self.subTest(judge=judge.reply or 'raises'):
        rec = self._judge_one('[-70.0]', judge)
        self.assertEqual((rec['status'], rec['score']), ('error', 0.0))

  def test_main_with_command_judge(self):
    with tempfile.TemporaryDirectory() as tmp:
      dev = os.path.join(tmp, 'dev.json')
      with open(dev, 'w', encoding='utf-8') as f:
        json.dump({'benchmark': 'GeoKTools', 'version': 'test', 'cases': [self.case]}, f)
      preds = os.path.join(tmp, 'answers.jsonl')
      _write_jsonl(preds, [{'query_id': self.case['query_id'], 'response': '[-70.0]'}])
      stub = os.path.join(tmp, 'judge.py')
      with open(stub, 'w', encoding='utf-8') as f:
        f.write('import sys\n'
                'prompt = sys.stdin.buffer.read().decode("utf-8")\n'
                'assert "Golden Ground Truth:" in prompt\n'
                'print(\'{"answer_accuracy": "Minor Noise", "overall_score": 0.75}\')\n')
      out = os.path.join(tmp, 'judged.json')
      good = f'"{sys.executable}" "{stub}"'
      bad = f'"{sys.executable}" -c "import sys; sys.exit(3)"'
      with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        rc_good = run_llm_judge.main(['--predictions', preds, '--dev_set', dev, '--judge', 'command',
                                      '--judge_command', good, '--n_boot', '10', '--output', out])
        with open(out, encoding='utf-8') as f:
          good_results = json.load(f)
        rc_bad = run_llm_judge.main(['--predictions', preds, '--dev_set', dev, '--judge', 'command',
                                     '--judge_command', bad, '--n_boot', '10', '--output', out])
        with open(out, encoding='utf-8') as f:
          bad_results = json.load(f)
    self.assertEqual(rc_good, 0)
    self.assertAlmostEqual(good_results['overall']['mean_score'], 0.75)
    self.assertEqual(rc_bad, 1)
    self.assertEqual(bad_results['overall']['errors'], 1)


if __name__ == '__main__':
  unittest.main()
