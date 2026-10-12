# Climate Risk: Projected Water Stress Within Region Radial Buffer

- **Template ID:** `k2_climate_risk_buffer_water_stress`
- **Tool Complexity Level:** `K=2`
- **Dev Set Instances:** 4 (`geoktools_dev_017`, `geoktools_dev_018`, `geoktools_dev_020`, `geoktools_dev_022`)

---

## Query Template

```text
For the center of {region_name}, {state_name} with a {radius_meters}m radius, What is the projected water stress {metric_type} in {year} under the {scenario} scenario? {metric_type_cap}: __
```

---

## Parameter Space (Sampled per Instance)

| Parameter | Type | Example Value (from `geoktools_dev_017`) |
|---|---|---|
| `metric_type` | `str` | `category` |
| `metric_type_cap` | `str` | `Category` |
| `radius_meters` | `int` | `1449` |
| `region_name` | `str` | `Miami` |
| `scenario` | `str` | `SSP370` |
| `state_name` | `str` | `Florida` |
| `year` | `int` | `2050` |

---

## Reference Solver (Pseudocode)

```text
1. RESOLVE the center point of `{region_name}, {state_name}` with a place-name lookup (POI data).
2. BUFFER the point by `{radius_meters}` meters (circular polygon).
3. LOAD Earth Engine `WRI/Aqueduct_Water_Risk/V4/future_annual` and rasterize the water stress score for `{scenario}` / `{year}`
   (SSP370 → `bau{yy}_ws_x_s`, SSP585 → `pes{yy}_ws_x_s`, where `yy` = 30, 50 or 80).
4. EXTRACT the spatial mean of the score over the buffer at a 10 km scale (`score`). If the buffer covers no pixel
   center, use the value of the pixel that contains the buffer's centroid.
5. MAP the score to a category:
   score < 1 → "Low (<10%)"; < 2 → "Low-medium (10-20%)"; < 3 → "Medium-high (20-40%)";
   < 4 → "High (40-80%)"; < 5 → "Extremely high (>80%)"; otherwise → "Arid and low water use".
6. RETURN `[round(score, 2)]` if `{metric_type}` is `score`, else `[category]`.
```

---

## Required Tools & External Data Sources

- POI Tool (center point of the named place)
- Earth Engine: WRI Aqueduct 4.0 future annual water stress (`WRI/Aqueduct_Water_Risk/V4/future_annual`)

---

## Example Instantiated Dev Case (`geoktools_dev_017`)

**Instantiated Query:**
> Respond with just a JSON list of values for filling in the blanks, with quotes around strings and no quotes around numeric values. If there is more than one possible answer, use the following tie-breaking rules: for strings, provide the lexicographically smallest value; for numbers, provide the smallest numeric value. For the center of Miami, Florida with a 1449m radius, What is the projected water stress category in 2050 under the SSP370 scenario? Category: __

**Golden Answer:**
```json
["Low-medium (10-20%)"]
```
