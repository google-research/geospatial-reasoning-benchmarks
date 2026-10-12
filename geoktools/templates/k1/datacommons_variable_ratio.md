# Data Commons Subregion Variable Ratio Ranking

- **Template ID:** `k1_datacommons_variable_ratio`
- **Tool Complexity Level:** `K=1`
- **Dev Set Instances:** 5 (`geoktools_dev_005`, `geoktools_dev_007`, `geoktools_dev_009`, `geoktools_dev_011`, `geoktools_dev_013`)

---

## Query Template

```text
Which {region_type} in {parent_region} had the {ordinal_string}{superlative} ratio of {dc_stat_string_1} to {dc_stat_string_2} as of {year}? Consider only {region_type_plural} where the {dc_stat_string_2} is not 0. {region_type_cap}: __, Ratio (0.0000): __
```

---

## Parameter Space (Sampled per Instance)

| Parameter | Type | Example Value (from `geoktools_dev_005`) |
|---|---|---|
| `dc_stat_1` | `str` | `Count_Household_NoInternetAccess` |
| `dc_stat_2` | `str` | `Count_Household_NoComputer` |
| `dc_stat_string_1` | `str` | `number of households without internet` |
| `dc_stat_string_2` | `str` | `number of households without a computer` |
| `ordinal` | `int` | `7` |
| `ordinal_string` | `str` | `seventh-` |
| `parent_region` | `str` | `Kentucky` |
| `region_type` | `str` | `county` |
| `region_type_cap` | `str` | `County` |
| `region_type_plural` | `str` | `counties` |
| `superlative` | `str` | `highest` |
| `tool_region_type` | `str` | `county` |
| `year` | `int` | `2019` |

---

## Reference Solver (Pseudocode)

```text
1. RESOLVE `{parent_region}` to its Data Commons DCID and query child places of type `{region_type}`.
2. FETCH Data Commons observations as of `{year}` for both statistical variables (`{dc_stat_1}` and `{dc_stat_2}`) across all child `{region_type_plural}`.
3. FILTER out any subregion where `{dc_stat_2} == 0` or either observation is missing.
4. COMPUTE `ratio = value(dc_stat_1) / value(dc_stat_2)` for each remaining subregion.
5. RANK subregions by `ratio` and SELECT the `{ordinal}`-th `{superlative}` (`highest` or `lowest`) subregion.
6. RETURN `[winning_region_name, round(ratio, 4)]`.
```

---

## Required Tools & External Data Sources

- Data Commons API (`api.datacommons.org/v2/resolve`, `v2/observation`)

---

## Example Instantiated Dev Case (`geoktools_dev_005`)

**Instantiated Query:**
> Respond with just a JSON list of values for filling in the blanks, with quotes around strings and no quotes around numeric values. If there is more than one possible answer, use the following tie-breaking rules: for strings, provide the lexicographically smallest value; for numbers, provide the smallest numeric value. Which county in Kentucky had the seventh-highest ratio of number of households without internet to number of households without a computer as of 2019? Consider only counties where the number of households without a computer is not 0. County: __, Ratio (0.0000): __

**Golden Answer:**
```json
["Henry County", 1.6154]
```
