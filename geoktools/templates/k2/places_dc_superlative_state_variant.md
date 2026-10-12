# ⚠️ POIs + Data Commons: Most POIs Among Top-K Regions by Demographic Stat (Earlier Template Wording)

- **Template ID:** `k2_places_dc_superlative_state_variant`
- **Tool Complexity Level:** `K=2`
- **Dev Set Instances:** 1 (`geoktools_dev_074`)

> [!WARNING]
> **⚠️ Earlier wording of `k2_places_dc_superlative_substate`:**
> `geoktools_dev_074` records an earlier wording of the [`places_dc_superlative_substate.md`](places_dc_superlative_substate.md) template string, without `"in {parent_region}"`. The instantiated query does name the parent region ("4 postal codes in Maricopa County, Arizona"), and the solver and answer format are the same as on that page. Despite the template ID, this case is not about US states. It has its own page because its `question_template` string differs, which gives 19 unique template strings; every one of the 85 dev queries maps to a template page.

---

## Query Template

```text
Among the {region_count} {region_type_plural} with the {superlative} {dc_stat_string} as of {year}, which one has the most {entity}? {region_type_cap}: __,  {entity_cap} count: __
```

---

## Parameter Space (Sampled per Instance)

| Parameter | Type | Example Value (from `geoktools_dev_074`) |
|---|---|---|
| `dc_stat` | `str` | `Count_Household_NoComputer` |
| `dc_stat_string` | `str` | `number of households without a computer` |
| `dc_stat_string_cap` | `str` | `Number of households without a computer` |
| `entity` | `str` | `EV charging stations` |
| `entity_cap` | `str` | `Ev charging stations` |
| `parent_region` | `str` | `Maricopa County, Arizona` |
| `parent_region_string` | `str` | `, Maricopa County, Arizona` |
| `region_count` | `int` | `4` |
| `region_type` | `str` | `postal code` |
| `region_type_cap` | `str` | `Postal code` |
| `region_type_plural` | `str` | `postal codes` |
| `superlative` | `str` | `lowest` |
| `tool_region_type` | `str` | `us_postal_code` |
| `year` | `int` | `2022` |

---

## Reference Solver (Pseudocode)

```text
Same solver as `k2_places_dc_superlative_substate`:
1. QUERY Data Commons for `{dc_stat_string}` as of `{year}` across all `{region_type_plural}` within `{parent_region}`.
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

## Example Instantiated Dev Case (`geoktools_dev_074`)

**Instantiated Query:**
> Respond with just a JSON list of values for filling in the blanks, with quotes around strings and no quotes around numeric values. If there is more than one possible answer, use the following tie-breaking rules: for strings, provide the lexicographically smallest value; for numbers, provide the smallest numeric value. Among the 4 postal codes in Maricopa County, Arizona with the lowest number of households without a computer as of 2022, which one has the most EV charging stations? Postal code: __,  Ev charging stations count: __

**Golden Answer:**
```json
["85045", 0]
```
