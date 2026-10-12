# POIs + Data Commons + Location: Demographic Stat of Subregion Farthest from Landmark

- **Template ID:** `k3_places_dc_location_farthest_from_landmark`
- **Tool Complexity Level:** `K=3`
- **Dev Set Instances:** 5 (`geoktools_dev_006`, `geoktools_dev_008`, `geoktools_dev_010`, `geoktools_dev_012`, `geoktools_dev_014`)

---

## Query Template

```text
Identify the {region_type} in {parent_region} that is farthest away from {landmark_name}, and then determine the {dc_stat_string} in {year} for that {region_type}. Use the center point of {landmark_name} to represent it. Farthest away {region_type}: __, {dc_stat_string_cap}: __
```

---

## Parameter Space (Sampled per Instance)

| Parameter | Type | Example Value (from `geoktools_dev_006`) |
|---|---|---|
| `country_code_iso` | `str` | `US` |
| `dc_stat` | `str` | `Count_Person_65OrMoreYears` |
| `dc_stat_string` | `str` | `number of people over 65 years old` |
| `dc_stat_string_cap` | `str` | `Number of people over 65 years old` |
| `landmark_name` | `str` | `Carhenge` |
| `parent_region` | `str` | `Nebraska` |
| `region_type` | `str` | `county` |
| `region_type_cap` | `str` | `County` |
| `region_type_plural` | `str` | `counties` |
| `tool_region_type` | `str` | `county` |
| `year` | `int` | `2022` |

---

## Reference Solver (Pseudocode)

```text
1. RESOLVE center point coordinates `L` of `{landmark_name}` with a place-name lookup (POI data).
2. FETCH administrative polygons for all child `{region_type_plural}` in `{parent_region}`.
3. COMPUTE distance from landmark point `L` to each child `{region_type}` polygon (using AEQD projection) and identify `farthest_region` with the maximum distance.
4. QUERY Data Commons API for `{dc_stat_string}` (`{dc_stat}`) in `{year}` for `farthest_region`.
5. RETURN `[farthest_region_name, dc_stat_value]`.
```

---

## Required Tools & External Data Sources

- POI Tool (landmark location)
- Boundary Tool (administrative boundary polygons)
- Data Commons API (`api.datacommons.org/v2/observation`)

---

## Example Instantiated Dev Case (`geoktools_dev_006`)

**Instantiated Query:**
> Respond with just a JSON list of values for filling in the blanks, with quotes around strings and no quotes around numeric values. If there is more than one possible answer, use the following tie-breaking rules: for strings, provide the lexicographically smallest value; for numbers, provide the smallest numeric value. Identify the county in Nebraska that is farthest away from Carhenge, and then determine the number of people over 65 years old in 2022 for that county. Use the center point of Carhenge to represent it. Farthest away county: __, Number of people over 65 years old: __

**Golden Answer:**
```json
["Richardson County", 1898]
```
