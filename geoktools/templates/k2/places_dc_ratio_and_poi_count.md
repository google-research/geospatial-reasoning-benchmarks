# POIs + Data Commons: POI Count in Top Demographic Ratio Subregion

- **Template ID:** `k2_places_dc_ratio_and_poi_count`
- **Tool Complexity Level:** `K=2`
- **Dev Set Instances:** 5 (`geoktools_dev_061`, `geoktools_dev_064`, `geoktools_dev_066`, `geoktools_dev_067`, `geoktools_dev_073`)

---

## Query Template

```text
Which {region_type} in {parent_region} had the {ordinal_string}{superlative} ratio of {dc_stat_string_1} to {dc_stat_string_2} as of {year}? For that {region_type}, what is the number of {entity}? Consider only {region_type_plural} where the {dc_stat_string_2} is not 0. {region_type_cap}: __,  {entity_cap} count: __
```

---

## Parameter Space (Sampled per Instance)

| Parameter | Type | Example Value (from `geoktools_dev_061`) |
|---|---|---|
| `country_code_iso` | `str` | `US` |
| `dc_stat_1` | `str` | `Count_Person_DetailedEnrolledInCollegeUndergrad...` |
| `dc_stat_2` | `str` | `Count_Person_EducationalAttainmentBachelorsDegr...` |
| `dc_stat_string_1` | `str` | `number of undergraduate students` |
| `dc_stat_string_2` | `str` | `number of people with a bachelor's degree or hi...` |
| `entity` | `str` | `greek restaurants` |
| `entity_cap` | `str` | `Greek restaurants` |
| `ordinal` | `int` | `3` |
| `ordinal_string` | `str` | `third-` |
| `parent_region` | `str` | `Hawaii` |
| `parent_region_string` | `str` | `, Hawaii` |
| `region_type` | `str` | `county` |
| `region_type_cap` | `str` | `County` |
| `region_type_plural` | `str` | `counties` |
| `superlative` | `str` | `highest` |
| `tool_region_type` | `str` | `county` |
| `year` | `int` | `2022` |

---

## Reference Solver (Pseudocode)

```text
1. FETCH `{dc_stat_1}` and `{dc_stat_2}` as of `{year}` from Data Commons for all `{region_type_plural}` in `{parent_region}` (excluding subregions where `{dc_stat_2} == 0`).
2. COMPUTE `ratio = dc_stat_1 / dc_stat_2` and select the subregion with the `{ordinal}`-th `{superlative}` ratio.
3. COUNT `{entity}` (POI data) inside the winning `{region_type}`.
4. RETURN `[winning_region_name, poi_count]`.
```

---

## Required Tools & External Data Sources

- Data Commons API (`api.datacommons.org/v2/observation`)
- POI Tool (POI counts per region)

---

## Example Instantiated Dev Case (`geoktools_dev_061`)

**Instantiated Query:**
> Respond with just a JSON list of values for filling in the blanks, with quotes around strings and no quotes around numeric values. If there is more than one possible answer, use the following tie-breaking rules: for strings, provide the lexicographically smallest value; for numbers, provide the smallest numeric value. Which county in Hawaii had the third-highest ratio of number of undergraduate students to number of people with a bachelor's degree or higher as of 2022? For that county, what is the number of greek restaurants? Consider only counties where the number of people with a bachelor's degree or higher is not 0. County: __,  Greek restaurants count: __

**Golden Answer:**
```json
["Hawaii County", 0]
```
