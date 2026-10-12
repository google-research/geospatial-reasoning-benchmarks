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

"""Tests for geoktools.scoring.scoring_functions."""

import unittest

import numpy as np

from geoktools.scoring import scoring_functions

# (name, gold_response, response, expected_score)
_FILL_IN_THE_BLANKS_CASES = (
    ('perfect_match', '[100, "abc", "123", "2024-10-13"]',
     '[100.0, "abc", "123", "2024-10-13"]', 1.0),
    ('numeric_in_tolerance', '[100]', '[105]', 1.0),
    ('numeric_in_tolerance_negative', '[-100]', '[-95]', 1.0),
    ('numeric_out_of_tolerance', '[100]', '[111]', 0.89),
    ('string_exact_match', '["abc"]', '["abc"]', 1.0),
    ('string_county_suffix', '["fairfax"]', '["fairfax county"]', 1.0),
    ('numeric_string_exact', '["123"]', '["123"]', 1.0),
    ('numeric_string_mismatch', '["123"]', '["124"]', 0.0),
    ('date_exact', '["2024-10-13"]', '["2024-10-13"]', 1.0),
    ('date_mismatch', '["2024-10-13"]', '["2024-10-14"]', 0.0),
    ('partial_string_match', '["apple orange"]', '["apple"]', 0.67),
    ('mixed_types', '[10, "apple orange"]', '[11.1, "apple"]', 0.778),
    ('result_shorter', '[10, 20]', '[10]', 0.5),
    # score_fill_in_the_blanks ignores extra result items.
    ('result_longer', '[10, 20]', '[10, 20, 30]', 1.0),
    ('empty_response_str', '[10]', '', 0.0),
    ('response_no_json', '[10]', 'no json here', 0.0),
    ('response_invalid_json', '[10]', '[10,,]', 0.0),
    ('response_with_markdown', '[10]', '```json\n[10]\n```', 1.0),
    ('response_extract_number', '[10]', '["10 acres"]', 1.0),
    ('case_insensitivity', '["Abc"]', '["abc"]', 1.0),
    ('json_in_text', '[10]', 'The result is [10].', 1.0),
    ('prefix', '["Salem"]', '["Town of Salem"]', 1.0),
    ('suffix', '["Orange County"]', '["Orange County, CA"]', 1.0),
)

# (name, gold_response, response, expected_score)
_STRUCTURED_ANSWER_CASES = (
    ('perfect_match', '[100, "abc"]', '[100, "abc"]', 1.0),
    ('result_shorter', '[10, 20]', '[10]', 0.5),
    # score_structured_answer penalizes extra result items.
    ('result_longer', '[10, 20]', '[10, 20, 30]', 0.67),
    ('nested_list_perfect', '[[1, 2], "abc"]', '[[1, 2], "abc"]', 1.0),
    ('nested_list_partial', '[[1, 2], "abc"]', '[[1, 3], "abc"]', 0.875),
    ('nested_list_mismatch', '[[1, 2]]', '["abc"]', 0.0),
    ('numeric_in_list_tolerance', '[[100, 200]]', '[[105, 190]]', 1.0),
    ('list_length_mismatch_gold_longer', '[[1, 2, 3]]', '[[1, 2]]', 0.67),
    ('list_length_mismatch_result_longer', '[[1, 2]]', '[[1, 2, 3]]', 0.67),
    ('numeric_extraction_from_string', '[10]', '["the value is 10.5"]', 1.0),
    ('numeric_extraction_no_concatenation', '[1020]', '[[10, 20]]', 0.0),
    ('empty_nested_list', '[[]]', '[[]]', 1.0),
    ('deeply_nested', '[[[1]]]', '[[[1]]]', 1.0),
)


class ScoringFunctionsTest(unittest.TestCase):

  def setUp(self):
    super().setUp()
    np.random.seed(0)

  def test_score_fill_in_the_blanks(self):
    for name, gold, response, expected in _FILL_IN_THE_BLANKS_CASES:
      with self.subTest(name):
        self.assertAlmostEqual(
            scoring_functions.score_fill_in_the_blanks(gold, response), expected, places=2)

  def test_score_structured_answer(self):
    for name, gold, response, expected in _STRUCTURED_ANSWER_CASES:
      with self.subTest(name):
        self.assertAlmostEqual(
            scoring_functions.score_structured_answer(gold, response), expected, places=2)

  def test_score_structured_answer_invalid_gold_raises(self):
    with self.assertRaises(ValueError):
      scoring_functions.score_structured_answer('not json', '[1]')

  def test_score_fill_in_the_blanks_with_tolerance_ratio(self):
    self.assertAlmostEqual(
        scoring_functions.score_fill_in_the_blanks('[100]', '[120]', tolerance_ratio=0.2),
        1.0, places=2)

  def test_compute_confidence_intervals_empty(self):
    mean, (lower, upper) = scoring_functions.compute_confidence_intervals(
        [], 10, bayesian_smoothing=False)
    self.assertEqual(mean, 0.0)
    self.assertEqual(lower, 0.0)
    self.assertEqual(upper, 1.0)

  def test_compute_confidence_intervals_all_ones_no_missing(self):
    mean, (lower, upper) = scoring_functions.compute_confidence_intervals(
        [1.0, 1.0], 2, n_boot=100, bayesian_smoothing=False)
    self.assertAlmostEqual(mean, 1.0)
    self.assertAlmostEqual(lower, 1.0)
    self.assertAlmostEqual(upper, 1.0)

  def test_compute_confidence_intervals_all_zeros_no_missing(self):
    mean, (lower, upper) = scoring_functions.compute_confidence_intervals(
        [0.0, 0.0], 2, n_boot=100, bayesian_smoothing=False)
    self.assertAlmostEqual(mean, 0.0)
    self.assertAlmostEqual(lower, 0.0)
    self.assertAlmostEqual(upper, 0.0)

  def test_compute_confidence_intervals_all_ones_with_missing(self):
    mean, (lower, upper) = scoring_functions.compute_confidence_intervals(
        [1.0, 1.0], 4, n_boot=100, bayesian_smoothing=False, impute_mode='stochastic')
    self.assertAlmostEqual(mean, 1.0)
    self.assertAlmostEqual(lower, 1.0)
    self.assertAlmostEqual(upper, 1.0)

  def test_compute_confidence_intervals_mixed_no_missing(self):
    mean, (lower, upper) = scoring_functions.compute_confidence_intervals(
        [0.0, 1.0], 2, n_boot=1000, bayesian_smoothing=False)
    self.assertAlmostEqual(mean, 0.5, places=1)
    self.assertLessEqual(lower, mean)
    self.assertLessEqual(mean, upper)
    self.assertGreater(upper, lower)

  def test_compute_confidence_intervals_mixed_with_missing(self):
    mean, (lower, upper) = scoring_functions.compute_confidence_intervals(
        [0.0, 1.0], 4, n_boot=1000, bayesian_smoothing=False, impute_mode='stochastic')
    self.assertAlmostEqual(mean, 0.5, places=1)
    self.assertLessEqual(lower, mean)
    self.assertLessEqual(mean, upper)
    self.assertGreater(upper, lower)

  def test_compute_confidence_intervals_with_smoothing(self):
    # With smoothing, empty input becomes [0, 1], so the mean is 0.5.
    mean, (lower, upper) = scoring_functions.compute_confidence_intervals(
        [], 10, bayesian_smoothing=True)
    self.assertAlmostEqual(mean, 0.5, places=1)
    self.assertLess(lower, 0.5)
    self.assertGreater(upper, 0.5)

  def test_compute_confidence_intervals_mean_imputation(self):
    # Mean imputation gives a tighter interval than stochastic imputation. The
    # sample is large enough that neither interval saturates at [0, 1].
    observed = [0.0] * 10 + [1.0] * 10
    _, (lower_mean, upper_mean) = scoring_functions.compute_confidence_intervals(
        observed, 100, n_boot=2000, bayesian_smoothing=False, impute_mode='mean')
    _, (lower_stoch, upper_stoch) = scoring_functions.compute_confidence_intervals(
        observed, 100, n_boot=2000, bayesian_smoothing=False, impute_mode='stochastic')
    self.assertLess(upper_mean - lower_mean, upper_stoch - lower_stoch)

  def test_compute_confidence_intervals_is_reproducible_with_seed(self):
    scores = [0.0, 0.5, 1.0, 1.0]
    np.random.seed(7)
    first = scoring_functions.compute_confidence_intervals(
        scores, 4, n_boot=200, bayesian_smoothing=False)
    np.random.seed(7)
    second = scoring_functions.compute_confidence_intervals(
        scores, 4, n_boot=200, bayesian_smoothing=False)
    self.assertEqual(first, second)

  def test_compute_scrape_success_rate(self):
    for total, successful, expected in ((10, 5, 0.5), (10, 10, 1.0), (10, 0, 0.0), (0, 0, 1.0)):
      with self.subTest(total=total, successful=successful):
        self.assertAlmostEqual(
            scoring_functions.compute_scrape_success_rate(total, successful), expected)


if __name__ == '__main__':
  unittest.main()
