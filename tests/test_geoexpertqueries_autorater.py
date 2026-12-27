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

"""Tests for geoexpertqueries.autorater.run_autorater.

No network and no API key: the judge is replaced by stubs.
"""

import contextlib
import datetime
import io
import json
import os
import pathlib
import sys
import tempfile
import unittest

from geoexpertqueries.autorater import run_autorater

_ROOT = pathlib.Path(__file__).resolve().parent.parent
_DEV_SET = _ROOT / 'geoexpertqueries' / 'dev_queries.json'
_PROMPT_DIR = _ROOT / 'geoexpertqueries' / 'autorater'
_TOOLS = '- my_tool(x: int): Does a thing.\n- other_tool(): Does another thing.'
_LAST_LINE = 'Respond with ONLY the numeric score (0, 1, or 2) on the last line.'


def _load_dev_set() -> dict:
  with open(_DEV_SET, encoding='utf-8') as f:
    return json.load(f)


def _load_template(name: str) -> str:
  return (_PROMPT_DIR / f'{name}_autorater_prompt.txt').read_text(encoding='utf-8')


class _StubJudge:
  """Returns the given replies in order (cycling) and records the prompts."""

  def __init__(self, *replies: str, error: Exception | None = None):
    self.replies = replies
    self.error = error
    self.prompts = []

  def __call__(self, prompt: str) -> str:
    self.prompts.append(prompt)
    if self.error is not None:
      raise self.error
    return self.replies[(len(self.prompts) - 1) % len(self.replies)]


class ParseScoreTest(unittest.TestCase):

  def test_fenced_json_prefers_the_explicit_rating(self):
    cases = (
        ('```json\n{"score": 0, "reasoning": "Missing checks: 2."}\n```', 0),
        ('```json\n{"score": 2, "reasoning": "Missing checks: 0."}\n```', 2),
        ('```\n{"rating": "1", "reasoning": "Partial."}\n```', 1),
        ('```JSON\r\n{"Rating": 2, "notes": "See site 1."}\r\n```', 2),
        ('``` json\n{"Score": 1, "notes": "Missing checks: 2."}\n```', 1),
        ('```\tJSON \r{"score": 0, "notes": "See site 1."}\r```', 0),
        ('```json\n{"score": ' + '9' * 310 + '}\n```', None),
        # A quoted example before a final verdict is still a prose reply.
        ('```json\n{"score": 0}\n```\nFinal score: 2', 2),
    )
    for reply, expected in cases:
      with self.subTest(reply=reply):
        self.assertEqual(run_autorater.parse_score(reply), expected)

  def test_parse_score(self):
    cases = (
        ('2', 2),
        ('The plan is sound.\n\n1', 1),  # Score on the last line, as the prompts ask.
        ('Reasoning...\nFinal score: **2**', 2),
        ('Final answer: `1`.', 1),
        ('{"score": 0}', 0),
        ('{"rating": "2"}', 2),
        ('{"score": 5, "rating": 1}', 1),
        ('```json\n{"score": 2}\n```', 2),
        ('Score: 2\nThe agent used the right data.', 2),  # Leading labelled score.
        ('1\n\nDetails follow.', 1),  # Leading bare score.
        ('Rating = 0 - plan only', 0),
        ('2.0', 2),
        ('no rating here', None),
        ('', None),
        ('The score is 3', None),
        ('Score: 2/3 of the dimensions', None),
        ('version 1.2', None),
    )
    for reply, expected in cases:
      with self.subTest(reply=reply):
        self.assertEqual(run_autorater.parse_score(reply), expected)


class RenderPromptTest(unittest.TestCase):

  @classmethod
  def setUpClass(cls):
    super().setUpClass()
    cls.case = _load_dev_set()['cases'][0]
    cls.templates = {name: _load_template(name) for name in ('tool_agnostic', 'workflow')}

  def test_placeholders_are_filled(self):
    for name, template in self.templates.items():
      with self.subTest(name):
        prompt = run_autorater.render_prompt(template, self.case, 'TRACE', date_header=False,
                                             tool_manifest=_TOOLS)
        self.assertNotIn('{{', prompt)
        self.assertTrue(prompt.startswith('You are an expert GIS Analyst'))
        self.assertIn(f'<user_query>\n{self.case["query"]}\n</user_query>', prompt)
        self.assertIn(f'<golden_plan>\n{self.case["golden_workflow_raw"]}\n</golden_plan>',
                      prompt)
        self.assertIn('<generated_workflow>\nTRACE\n</generated_workflow>', prompt)
        self.assertIn(f'Available Tools:\n\n{_TOOLS}\n\n--- RATING SCALE ---', prompt)
        self.assertEqual(prompt.rstrip('\n').rsplit('\n', 1)[-1], _LAST_LINE)

  def test_sections_are_in_the_report_order(self):
    for name, template in self.templates.items():
      with self.subTest(name):
        prompt = run_autorater.render_prompt(template, self.case, 'TRACE', False, _TOOLS)
        positions = [prompt.index(s) for s in (
            '** CRITICAL PENALTY RULES **', '--- GENERATED WORKFLOW EVALUATION DIMENSIONS ---',
            '--- INPUTS ---', 'Available Tools:', '--- RATING SCALE ---', _LAST_LINE)]
        self.assertEqual(positions, sorted(positions))

  def test_date_header(self):
    template = self.templates['tool_agnostic']
    with_header = run_autorater.render_prompt(template, self.case, 'TRACE', True, _TOOLS)
    self.assertTrue(with_header.startswith(f'Today is {datetime.date.today()}. '))
    self.assertIn('training date.\n\nYou are an expert GIS Analyst', with_header)
    without = run_autorater.render_prompt(template, self.case, 'TRACE', False, _TOOLS)
    self.assertTrue(without.startswith('You are an expert GIS Analyst'))

  def test_without_tool_manifest_the_section_is_left_out(self):
    prompt = run_autorater.render_prompt(self.templates['tool_agnostic'], self.case, 'TRACE',
                                         False, None)
    self.assertNotIn('Available Tools', prompt)
    self.assertNotIn('{{', prompt)
    self.assertIn('</generated_workflow>\n\n--- RATING SCALE ---', prompt)

  def test_values_are_inserted_literally(self):
    prompt = run_autorater.render_prompt(self.templates['tool_agnostic'], self.case,
                                         'called {{ golden_plan }}', False, _TOOLS)
    self.assertIn('<generated_workflow>\ncalled {{ golden_plan }}\n</generated_workflow>', prompt)


class RateDevSetTest(unittest.TestCase):

  @classmethod
  def setUpClass(cls):
    super().setUpClass()
    cls.dev_set = _load_dev_set()
    cls.template = _load_template('tool_agnostic')

  def _rate(self, cases, traces, judge, num_runs=3):
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
      return run_autorater.rate_dev_set({'cases': cases}, traces, judge, self.template, num_runs)

  def test_ratings_are_mapped_and_averaged(self):
    cases = self.dev_set['cases'][:3]
    traces = {c['query_id']: 'trace' for c in cases}
    judge = _StubJudge('Good.\n2', '2', '2', '1', '0', '2', 'no score', 'none', '...')
    results = self._rate(cases, traces, judge)
    self.assertEqual([c['score'] for c in results['per_case']], [1.0, 0.5, 0.0])
    self.assertEqual([c['status'] for c in results['per_case']],
                     ['rated', 'rated', 'unparseable'])
    self.assertAlmostEqual(results['overall']['mean_score'], 0.5)
    self.assertEqual(results['overall']['unparseable_runs'], 3)
    self.assertEqual(len(judge.prompts), 9)

  def test_missing_trace_scores_zero(self):
    cases = self.dev_set['cases'][:2]
    results = self._rate(cases, {cases[0]['query_id']: 'trace'}, _StubJudge('2'))
    self.assertEqual([c['status'] for c in results['per_case']], ['rated', 'missing'])
    self.assertEqual(results['overall']['missing'], 1)
    self.assertAlmostEqual(results['overall']['mean_score'], 0.5)

  def test_judge_failure_is_an_error(self):
    cases = self.dev_set['cases'][:1]
    results = self._rate(cases, {cases[0]['query_id']: 'trace'},
                         _StubJudge(error=RuntimeError('boom')), num_runs=2)
    self.assertEqual(results['per_case'][0]['status'], 'error')
    self.assertEqual(results['per_case'][0]['score'], 0.0)
    self.assertEqual(results['overall']['errors'], 1)


class MainTest(unittest.TestCase):

  def setUp(self):
    super().setUp()
    tmp = tempfile.TemporaryDirectory()
    self.addCleanup(tmp.cleanup)
    self.tmp = tmp.name
    case = _load_dev_set()['cases'][0]
    self.dev = os.path.join(self.tmp, 'dev.json')
    with open(self.dev, 'w', encoding='utf-8') as f:
      json.dump({'benchmark': 'GeoExpertQueries', 'version': 'test', 'cases': [case]}, f)
    self.traces = os.path.join(self.tmp, 'traces.jsonl')
    with open(self.traces, 'w', encoding='utf-8') as f:
      f.write(json.dumps({'query_id': case['query_id'], 'agent_execution_trace': 'trace'}) + '\n')
    self.tools = os.path.join(self.tmp, 'tools.txt')
    with open(self.tools, 'w', encoding='utf-8') as f:
      f.write(_TOOLS + '\n')
    self.out = os.path.join(self.tmp, 'ratings.json')

  def _main(self, *args):
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
      return run_autorater.main(['--traces', self.traces, '--dev_set', self.dev, *args])

  def test_workflow_prompt_requires_tool_manifest(self):
    stderr = io.StringIO()
    with self.assertRaises(SystemExit) as cm, contextlib.redirect_stderr(stderr):
      run_autorater.main(['--traces', self.traces, '--dev_set', self.dev, '--prompt', 'workflow',
                          '--judge', 'command', '--judge_command', 'unused'])
    self.assertEqual(cm.exception.code, 2)
    self.assertIn('--tool_manifest is required with --prompt workflow', stderr.getvalue())

  def test_command_judge_receives_the_tool_manifest(self):
    needle = f'Available Tools:\n\n{_TOOLS}\n\n--- RATING SCALE ---'
    stub = os.path.join(self.tmp, 'judge.py')
    with open(stub, 'w', encoding='utf-8') as f:
      f.write('import sys\n'
              'prompt = sys.stdin.buffer.read().decode("utf-8")\n'
              'print("Looks right.")\n'
              f'print(2 if {needle!r} in prompt else 0)\n')
    rc = self._main('--prompt', 'workflow', '--tool_manifest', self.tools, '--judge', 'command',
                    '--judge_command', f'"{sys.executable}" "{stub}"', '--output', self.out)
    self.assertEqual(rc, 0)
    with open(self.out, encoding='utf-8') as f:
      results = json.load(f)
    self.assertAlmostEqual(results['overall']['mean_score'], 1.0)
    self.assertEqual(results['num_runs'], 1)
    self.assertEqual(results['judge_config']['tool_manifest'], self.tools)

  def test_failing_judge_command_exits_with_status_1(self):
    rc = self._main('--judge', 'command', '--num_runs', '1', '--output', self.out,
                    '--judge_command', f'"{sys.executable}" -c "import sys; sys.exit(3)"')
    self.assertEqual(rc, 1)
    with open(self.out, encoding='utf-8') as f:
      self.assertEqual(json.load(f)['overall']['errors'], 1)


if __name__ == '__main__':
  unittest.main()
