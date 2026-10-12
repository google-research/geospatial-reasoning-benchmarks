# POIs + Location: Subregion Ranking by Ratio of Two POI Categories

- **Template ID:** `k2_places_location_poi_pair_ratio`
- **Tool Complexity Level:** `K=2`
- **Dev Set Instances:** 5 (`geoktools_dev_040`, `geoktools_dev_044`, `geoktools_dev_049`, `geoktools_dev_053`, `geoktools_dev_058`)

---

## Query Template

```text
In which {region_type} in {parent_region} is the ratio of {entity_A} to {entity_B} the {ordinal_string}{superlative}? {region_type_cap}: __, Ratio (0.00): __
```

---

## Parameter Space (Sampled per Instance)

| Parameter | Type | Example Value (from `geoktools_dev_040`) |
|---|---|---|
| `country_code_iso` | `str` | `US` |
| `entity_A` | `str` | `parks` |
| `entity_B` | `str` | `restaurants` |
| `ordinal` | `int` | `4` |
| `ordinal_string` | `str` | `fourth-` |
| `parent_region` | `str` | `Bedford County, Virginia` |
| `region_type` | `str` | `postal code` |
| `region_type_cap` | `str` | `Postal code` |
| `region_type_plural` | `str` | `postal codes` |
| `superlative` | `str` | `highest` |
| `tool_region_type` | `str` | `us_postal_code` |

---

## Reference Solver (Pseudocode)

```text
1. FETCH list of child `{region_type_plural}` in `{parent_region}` via the Boundary tool.
2. FOR EACH child `{region_type}`, count `{entity_A}` and `{entity_B}` (POI data; filtering out subregions where `count(entity_B) == 0`).
3. COMPUTE `ratio = count(entity_A) / count(entity_B)` for each subregion.
4. RANK subregions and SELECT the `{ordinal}`-th `{superlative}` subregion.
5. RETURN `[winning_region_name, round(ratio, 2)]`.
```

---

## Required Tools & External Data Sources

- Boundary Tool (child administrative areas of a region)
- POI Tool (POI counts per region)

---

## Example Instantiated Dev Case (`geoktools_dev_040`)

**Instantiated Query:**
> Respond with just a JSON list of values for filling in the blanks, with quotes around strings and no quotes around numeric values. If there is more than one possible answer, use the following tie-breaking rules: for strings, provide the lexicographically smallest value; for numbers, provide the smallest numeric value. In which postal code in Bedford County, Virginia is the ratio of parks to restaurants the fourth-highest? Postal code: __, Ratio (0.00): __

**Golden Answer:**
```json
["24104", 0.57]
```
