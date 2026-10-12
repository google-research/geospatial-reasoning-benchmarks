# POIs + Data Commons: Most POIs Among Top-K Regions by Demographic Stat

- **Template ID:** `k2_places_dc_superlative_substate`
- **Tool Complexity Level:** `K=2`
- **Dev Set Instances:** 3 (`geoktools_dev_075`, `geoktools_dev_076`, `geoktools_dev_077`)

---

## Query Template

```text
Among the {region_count} {region_type_plural} in {parent_region} with the {superlative} {dc_stat_string} as of {year}, which one has the most {entity}? {region_type_cap}: __,  {entity_cap} count: __
```

---

## Parameter Space (Sampled per Instance)

| Parameter | Type | Example Value (from `geoktools_dev_075`) |
|---|---|---|
| `dc_stat` | `str` | `Count_Person_DetailedEnrolledInCollegeUndergrad...` |
| `dc_stat_string` | `str` | `number of undergraduate students` |
| `dc_stat_string_cap` | `str` | `Number of undergraduate students` |
| `entity` | `str` | `movie theaters` |
| `entity_cap` | `str` | `Movie theaters` |
| `parent_region` | `str` | `Alabama` |
| `region_count` | `int` | `3` |
| `region_type` | `str` | `county` |
| `region_type_cap` | `str` | `County` |
| `region_type_plural` | `str` | `counties` |
| `superlative` | `str` | `lowest` |
| `tool_region_type` | `str` | `county` |
| `year` | `int` | `2020` |

---

## Reference Solver (Pseudocode)

```text
1. QUERY Data Commons for `{dc_stat_string}` as of `{year}` across all `{region_type_plural}` within `{parent_region}` (e.g. counties in Alabama, or states in the United States).
2. SORT the regions by `{dc_stat_string}` and SELECT the top `{region_count}` according to `{superlative}` (`highest` or `lowest`).
3. FOR EACH candidate region in the top `{region_count}`:
   a. COUNT `{entity}` (POI data) within that region.
4. SELECT the candidate with the maximum `{entity}` count and RETURN `[winning_region_name, max_entity_count]`.
```

---

## Required Tools & External Data Sources

- Data Commons API (`api.datacommons.org/v2/observation`)
- POI Tool (POI counts per region)

---

## Example Instantiated Dev Case (`geoktools_dev_075`)

**Instantiated Query:**
> Respond with just a JSON list of values for filling in the blanks, with quotes around strings and no quotes around numeric values. If there is more than one possible answer, use the following tie-breaking rules: for strings, provide the lexicographically smallest value; for numbers, provide the smallest numeric value. Among the 3 counties in Alabama with the lowest number of undergraduate students as of 2020, which one has the most movie theaters? County: __,  Movie theaters count: __

**Golden Answer:**
```json
["Conecuh County", 0]
```
