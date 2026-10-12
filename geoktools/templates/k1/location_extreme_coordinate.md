# Administrative Boundary Extreme Coordinate

- **Template ID:** `k1_location_extreme_coordinate`
- **Tool Complexity Level:** `K=1`
- **Dev Set Instances:** 5 (`geoktools_dev_000`, `geoktools_dev_001`, `geoktools_dev_002`, `geoktools_dev_003`, `geoktools_dev_004`)

---

## Query Template

```text
What is the {direction_extreme} {coordinate_type} of {specific_region_string}{parent_region_string}? Round to two decimal places. {coordinate_type_cap}: __
```

---

## Parameter Space (Sampled per Instance)

| Parameter | Type | Example Value (from `geoktools_dev_000`) |
|---|---|---|
| `coordinate_type` | `str` | `longitude` |
| `coordinate_type_cap` | `str` | `Longitude` |
| `country_code_iso` | `str` | `US` |
| `direction` | `str` | `east` |
| `direction_extreme` | `str` | `easternmost` |
| `parent_region` | `str` | `` |
| `parent_region_string` | `str` | `` |
| `region_type` | `str` | `state` |
| `specific_region` | `str` | `Rhode Island` |
| `specific_region_string` | `str` | `Rhode Island` |
| `tool_region_type` | `str` | `region` |

---

## Reference Solver (Pseudocode)

```text
1. RESOLVE administrative boundary polygon for `{specific_region}` (of type `{region_type}`) within `{parent_region}` (country `{country_code_iso}`).
2. CONVERT geometry to EPSG:4326 (WGS84 latitude/longitude) GeoDataFrame and extract total bounding box `(min_lon, min_lat, max_lon, max_lat)`.
3. SELECT coordinate extremity based on `{direction}` (`north` -> `max_lat`, `south` -> `min_lat`, `east` -> `max_lon`, `west` -> `min_lon`).
4. ROUND value to 2 decimal places and RETURN `[extreme_coordinate]`.
```

---

## Required Tools & External Data Sources

- Boundary Tool (administrative boundaries: Who's On First; Overture Maps / US Census are public equivalents)

---

## Example Instantiated Dev Case (`geoktools_dev_000`)

**Instantiated Query:**
> Respond with just a JSON list of values for filling in the blanks, with quotes around strings and no quotes around numeric values. If there is more than one possible answer, use the following tie-breaking rules: for strings, provide the lexicographically smallest value; for numbers, provide the smallest numeric value. What is the easternmost longitude of Rhode Island? Round to two decimal places. Longitude: __

**Golden Answer:**
```json
[-71.09]
```
