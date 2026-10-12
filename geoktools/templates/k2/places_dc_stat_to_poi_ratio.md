# POIs + Data Commons: Highest Ratio of Demographic Stat to POI Count

- **Template ID:** `k2_places_dc_stat_to_poi_ratio`
- **Tool Complexity Level:** `K=2`
- **Dev Set Instances:** 4 (`geoktools_dev_078`, `geoktools_dev_079`, `geoktools_dev_080`, `geoktools_dev_081`)

---

## Query Template

```text
Which {region_type} in {parent_region} has the highest ratio of {dc_stat_string} to number of {entity}, as of {year}? Round to two decimal places. Consider only {region_type_plural} that have at least one {entity_singular}. {region_type_cap}: __,  Ratio: __
```

---

## Parameter Space (Sampled per Instance)

| Parameter | Type | Example Value (from `geoktools_dev_078`) |
|---|---|---|
| `country_code_iso` | `str` | `US` |
| `dc_stat` | `str` | `Count_Person_EducationalAttainmentBachelorsDegr...` |
| `dc_stat_string` | `str` | `number of people with a bachelor's degree or hi...` |
| `dc_stat_string_cap` | `str` | `Number of people with a bachelor's degree or hi...` |
| `entity` | `str` | `greek restaurants` |
| `entity_cap` | `str` | `Greek restaurants` |
| `entity_singular` | `str` | `greek restaurant` |
| `parent_region` | `str` | `the United States` |
| `parent_region_string` | `str` | `, the United States` |
| `region_type` | `str` | `state` |
| `region_type_cap` | `str` | `State` |
| `region_type_plural` | `str` | `states` |
| `tool_region_type` | `str` | `region` |
| `year` | `int` | `2021` |

---

## Reference Solver (Pseudocode)

```text
1. FETCH `{dc_stat_string}` as of `{year}` from Data Commons for all `{region_type_plural}` in `{parent_region}`.
2. COUNT `{entity}` (POI data) in each subregion, filtering to subregions with `entity_count >= 1`.
3. COMPUTE `ratio = dc_stat_value / entity_count` for each qualifying subregion.
4. SELECT the subregion with the maximum `ratio` and RETURN `[winning_region_name, round(max_ratio, 2)]`.
```

---

## Required Tools & External Data Sources

- Data Commons API (`api.datacommons.org/v2/observation`)
- POI Tool (POI counts per region)

---

## Example Instantiated Dev Case (`geoktools_dev_078`)

**Instantiated Query:**
> Respond with just a JSON list of values for filling in the blanks, with quotes around strings and no quotes around numeric values. If there is more than one possible answer, use the following tie-breaking rules: for strings, provide the lexicographically smallest value; for numbers, provide the smallest numeric value. Which state in the United States has the highest ratio of number of people with a bachelor's degree or higher to number of greek restaurants, as of 2021? Round to two decimal places. Consider only states that have at least one greek restaurant. State: __,  Ratio: __

**Golden Answer:**
```json
["Puerto Rico", 219370.0]
```
