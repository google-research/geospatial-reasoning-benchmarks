# POIs + Location: Pairwise Regional POI Density Comparison

- **Template ID:** `k2_places_location_poi_density_comparison`
- **Tool Complexity Level:** `K=2`
- **Dev Set Instances:** 5 (`geoktools_dev_062`, `geoktools_dev_065`, `geoktools_dev_068`, `geoktools_dev_070`, `geoktools_dev_071`)

---

## Query Template

```text
Between {specific_region_string_1}{parent_region_string_1} and {specific_region_string_2}{parent_region_string_2}, which one has a higher density of {entity}? If they have the same density, respond with 'Tie'. Density should be calculated as the number of {entity} divided by the land area of the {region_type}. {region_type_cap}: __
```

---

## Parameter Space (Sampled per Instance)

| Parameter | Type | Example Value (from `geoktools_dev_062`) |
|---|---|---|
| `country_code_iso` | `str` | `US` |
| `entity` | `str` | `greek restaurants` |
| `entity_cap` | `str` | `Greek restaurants` |
| `parent_region_1` | `str` | `` |
| `parent_region_2` | `str` | `` |
| `parent_region_string_1` | `str` | `` |
| `parent_region_string_2` | `str` | `` |
| `region_type` | `str` | `postal code` |
| `region_type_cap` | `str` | `Postal code` |
| `region_type_plural` | `str` | `postal codes` |
| `specific_region_1` | `str` | `78660` |
| `specific_region_2` | `str` | `77494` |
| `specific_region_string_1` | `str` | `zip code 78660` |
| `specific_region_string_2` | `str` | `zip code 77494` |
| `tool_region_type` | `str` | `us_postal_code` |

---

## Reference Solver (Pseudocode)

```text
1. FETCH administrative boundary polygons for `{specific_region_1}` and `{specific_region_2}` and compute their geodesic/projected land areas (`area_1`, `area_2`).
2. COUNT `{entity}` (POI data) in each region, giving `count_1` and `count_2`.
3. COMPUTE `density_1 = count_1 / area_1` and `density_2 = count_2 / area_2`.
4. COMPARE densities and RETURN `[specific_region_1]` if `density_1 > density_2`, `[specific_region_2]` if `density_2 > density_1`, or `['Tie']`.
```

---

## Required Tools & External Data Sources

- Boundary Tool (administrative boundary polygons)
- POI Tool (POI counts per region)

---

## Example Instantiated Dev Case (`geoktools_dev_062`)

**Instantiated Query:**
> Respond with just a JSON list of values for filling in the blanks, with quotes around strings and no quotes around numeric values. If there is more than one possible answer, use the following tie-breaking rules: for strings, provide the lexicographically smallest value; for numbers, provide the smallest numeric value. Between zip code 78660 and zip code 77494, which one has a higher density of greek restaurants? If they have the same density, respond with 'Tie'. Density should be calculated as the number of greek restaurants divided by the land area of the postal code. Postal code: __

**Golden Answer:**
```json
["Tie"]
```
