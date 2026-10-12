# Climate Risk: Projected Water Stress Score Difference Within City Radial Buffer

- **Template ID:** `k2_climate_risk_city_buffer_water_stress_diff`
- **Tool Complexity Level:** `K=2`
- **Dev Set Instances:** 3 (`geoktools_dev_063`, `geoktools_dev_069`, `geoktools_dev_072`)

---

## Query Template

```text
For the center of {city_name}, {state_name} with a {radius_meters}m radius, What is the projected difference in the water stress score between {year1} and {year2} under the {scenario} scenario? Change in Score: __
```

---

## Parameter Space (Sampled per Instance)

| Parameter | Type | Example Value (from `geoktools_dev_063`) |
|---|---|---|
| `city_name` | `str` | `Washington` |
| `radius_meters` | `int` | `1405` |
| `scenario` | `str` | `SSP370` |
| `state_name` | `str` | `District of Columbia` |
| `year1` | `int` | `2030` |
| `year2` | `int` | `2050` |

---

## Reference Solver (Pseudocode)

```text
1. RESOLVE the center point of `{city_name}, {state_name}` with a place-name lookup (POI data).
2. BUFFER the point by `{radius_meters}` meters (circular polygon).
3. FOR EACH year in (`{year1}`, `{year2}`):
   a. LOAD Earth Engine `WRI/Aqueduct_Water_Risk/V4/future_annual` and rasterize the water stress score for
      `{scenario}` / year (SSP370 → `bau{yy}_ws_x_s`, SSP585 → `pes{yy}_ws_x_s`, where `yy` = 30, 50 or 80).
   b. EXTRACT the spatial mean of the score over the buffer at a 10 km scale. If the buffer covers no pixel center,
      use the value of the pixel that contains the buffer's centroid.
4. COMPUTE `diff = score(year2) - score(year1)`.
5. RETURN `[round(diff, 2)]`.
```

---

## Required Tools & External Data Sources

- POI Tool (center point of the named city)
- Earth Engine: WRI Aqueduct 4.0 future annual water stress (`WRI/Aqueduct_Water_Risk/V4/future_annual`)

---

## Example Instantiated Dev Case (`geoktools_dev_063`)

**Instantiated Query:**
> Respond with just a JSON list of values for filling in the blanks, with quotes around strings and no quotes around numeric values. If there is more than one possible answer, use the following tie-breaking rules: for strings, provide the lexicographically smallest value; for numbers, provide the smallest numeric value. For the center of Washington, District of Columbia with a 1405m radius, What is the projected difference in the water stress score between 2030 and 2050 under the SSP370 scenario? Change in Score: __

**Golden Answer:**
```json
[0.18]
```
