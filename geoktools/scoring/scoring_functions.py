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

"""Custom scoring functions for geospatial reasoning evals."""

import functools
import json
import logging
import re
from typing import Any

import numpy as np

from rouge_score import rouge_scorer as rouge_scorer_lib


@functools.lru_cache(maxsize=10)
def _get_rouge_scorer(rouge_type: str) -> rouge_scorer_lib.RougeScorer:
  """Returns a RougeScorer object for the given rouge type."""
  return rouge_scorer_lib.RougeScorer(rouge_types=[rouge_type])


def score_structured_answer(
    gold_response: str, response: str, tolerance_ratio: float = 0.1
) -> float:
  """Scores a structured response against a gold response.

  The function compares a model's response, expected to be a JSON list, against
  a gold standard JSON list. Numeric values are scored based on tolerance and
  MAPE, while string values use Rouge-L f-measure. Comparison is recursive for
  nested lists.

  Args:
    gold_response: The gold standard response as a JSON string.
    response: The model's generated response string.
    tolerance_ratio: The tolerance ratio for numeric values.

  Returns:
    A float representing the average score across all items in the lists.
  """
  try:
    gold = json.loads(gold_response.lower())
  except (json.JSONDecodeError, AttributeError) as e:
    raise ValueError(f'Invalid gold response: {e}') from e

  result = None
  if response:
    # Extract the JSON list from the response.
    match = re.search(r'(\[.+\])', response, re.DOTALL)
    if match:
      try:
        result = json.loads(match.group(0).lower())
      except json.JSONDecodeError:
        logging.info('Malformed JSON in response: %s', response)

  if gold is None or result is None:
    return 0.0

  if not isinstance(gold, list) or not isinstance(result, list):
    logging.info('Expected JSON lists for comparison.')
    return 0.0

  return _score_nested(gold, result, tolerance_ratio)


def score_fill_in_the_blanks(
    gold_response: str, response: str, tolerance_ratio: float = 0.1
) -> float:
  """Scores a fill-in-the-blanks response against a gold response.

  The function compares a model's response, expected to be a JSON list, against
  a gold standard JSON list. Numeric values are scored based on tolerance and
  MAPE, while string values use Rouge-L f-measure.

  Args:
    gold_response: The gold standard response as a JSON string.
    response: The model's generated response string.
    tolerance_ratio: The tolerance ratio for numeric values.

  Returns:
    A float representing the average score across all items in the lists.
  """
  try:
    gold_values = json.loads(gold_response.lower())
  except (json.JSONDecodeError, AttributeError) as e:
    logging.info('Invalid gold response: %s', e)
    return 0.0

  if not isinstance(gold_values, list):
    logging.info(
        'Expected JSON list for gold response, but got: %s', gold_values
    )
    return 0.0

  if not response:
    logging.info('Empty response.')
    return 0.0
  # Extract the JSON list from the response.
  response_match = re.search(r'(\[.+\])', response, re.DOTALL)
  if not response_match:
    logging.info('Malformed response: %s', response)
    return 0.0

  response_str = response_match.group(0).lower()
  try:
    result_values = json.loads(response_str)
  except json.JSONDecodeError as e:
    logging.info(e)
    return 0.0

  partial_scores = []
  for i, gold_value in enumerate(gold_values):
    if len(result_values) <= i:
      partial_scores.append(0.0)
      continue

    result_value = result_values[i]
    if isinstance(gold_value, (int, float)):
      num_gold = gold_value
      num_result = result_value
      if not isinstance(num_result, (int, float)):
        try:
          # Try to extract a number from the result.
          num_result = float(
              ''.join(re.findall(r'-?\d|\.+', str(result_value)))
          )
        except (ValueError, TypeError):
          logging.info(
              'Expected numeric value %f but got %s', num_gold, result_value
          )
          partial_scores.append(0.0)
          continue
      if num_gold == 0:  # Separate handling for 0 to avoid division by 0.
        partial_scores.append(float(num_result == 0))
        continue
      tolerance = abs(num_gold * tolerance_ratio)
      if (
          num_result >= num_gold - tolerance
          and num_result <= num_gold + tolerance
      ):
        partial_scores.append(1.0)
      else:
        mape = abs((num_result - num_gold) / num_gold)
        partial_scores.append(max(1 - mape, 0.0))
    else:
      gold_value_str = _strip_stopwords(str(gold_value))
      result_value_str = _strip_stopwords(str(result_value))
      rouge_scorer = _get_rouge_scorer('rougeL')
      rouge = rouge_scorer.score(gold_value_str, result_value_str)
      partial_scores.append(rouge['rougeL'].fmeasure)

  return sum(partial_scores) / len(partial_scores)


def _score_nested(gold: Any, result: Any, tolerance_ratio: float) -> float:
  """Recursively scores gold against result."""
  if isinstance(gold, list):
    if not isinstance(result, list) or not gold:
      return 1.0 if gold == result else 0.0

    element_scores = []
    max_len = max(len(gold), len(result))
    for i in range(max_len):
      gold_item = gold[i] if i < len(gold) else None
      result_item = result[i] if i < len(result) else None
      if gold_item is not None:
        element_scores.append(
            _score_nested(gold_item, result_item, tolerance_ratio)
        )
      else:
        # Extra item in result that has no corresponding gold item.
        element_scores.append(0.0)

    return sum(element_scores) / max_len

  if isinstance(gold, (int, float)):
    return _score_numeric(gold, result, tolerance_ratio)

  # Fallback for strings and other scalars
  return _score_strings(str(gold), str(result) if result is not None else '')


def _score_numeric(gold: float, result: Any, tolerance_ratio: float) -> float:
  """Handles numeric comparison with tolerance."""
  if not isinstance(result, (int, float)):
    if not isinstance(result, str):
      return 0.0
    # Try to extract a single number from string
    matches = re.findall(r'-?\d+\.?\d*|\.\d+', result)
    if not matches:
      return 0.0
    result = float(matches[0])

  if gold == 0:
    return float(result == 0)

  tolerance = abs(gold * tolerance_ratio)
  if abs(result - gold) <= tolerance:
    return 1.0

  mape = abs((result - gold) / gold)
  return max(1 - mape, 0.0)


def _score_strings(gold: str, result: str) -> float:
  """Handles string comparison using ROUGE-L."""
  gold_stripped = _strip_stopwords(gold)
  result_stripped = _strip_stopwords(result)
  rouge_scorer = _get_rouge_scorer('rougeL')
  rouge = rouge_scorer.score(gold_stripped, result_stripped)
  return rouge['rougeL'].fmeasure


def _strip_stopwords(text: str) -> str:
  """Strips common stopwords and characters that should not impact scoring."""
  text = text.strip()
  text = re.sub(r' (county|parish|census area).*', '', text)
  text = re.sub(r'(city|town) of ', '', text)
  text = text.replace('-', '')
  return text


def compute_confidence_intervals(
    observed_results: list[float],
    total_set_size: int,
    n_boot: int = 10000,
    confidence: float = 0.95,
    impute_mode: str = 'mean',
    bayesian_smoothing: bool = True,
) -> tuple[float, tuple[float, float]]:
  """Computes confidence intervals for a sample of results.

  Implementation based on finite population imputation bootstrapping.

  Args:
    observed_results: scores for each item in the sample
    total_set_size: integer, the fixed N of the original eval set
    n_boot: number of bootstrap iterations
    confidence: confidence level for the interval
    impute_mode: how to impute missing values ('mean' or 'stochastic')
    bayesian_smoothing: whether to use bayesian smoothing

  Returns:
    A tuple of (mean, (lower_bound, upper_bound)).
  """
  observed = np.array(observed_results)
  if bayesian_smoothing:
    observed = np.append(observed, [0.0, 1.0])
  n = len(observed)

  # Handle edge case where scrape failed completely
  if n == 0:
    return 0.0, (0.0, 1.0)

  bootstrap_means = []
  for _ in range(n_boot):
    resampled_sample = np.random.choice(observed, size=n, replace=True)
    sample_sum = resampled_sample.sum()
    p_star = sample_sum / n
    n_missing = total_set_size - n
    imputed_sum = 0
    if n_missing > 0:
      if impute_mode == 'stochastic':
        imputed_sum = np.random.binomial(n_missing, p_star)
      elif impute_mode == 'mean':
        imputed_sum = n_missing * p_star
    virtual_total_score = (sample_sum + imputed_sum) / total_set_size
    bootstrap_means.append(virtual_total_score)

  alpha = (1 - confidence) / 2
  lower = np.percentile(bootstrap_means, alpha * 100)
  upper = np.percentile(bootstrap_means, (1 - alpha) * 100)

  return np.mean(bootstrap_means), (lower, upper)


def compute_scrape_success_rate(num_prompts: int, num_responses: int) -> float:
  """Computes the scrape success rate from prompt and response counts."""
  if num_responses > num_prompts:
    raise ValueError('num_responses cannot be greater than num_prompts')
  if num_prompts == 0:
    return 1.0
  return num_responses / num_prompts
