# Earth Engine Climate Risk: Projected Water Stress Metric (Admin Boundary)

- **Template ID:** `k2_climate_risk_ee_admin_water_stress`
- **Tool Complexity Level:** `K=2`
- **Dev Set Instances:** 5 (`geoktools_dev_015`, `geoktools_dev_016`, `geoktools_dev_019`, `geoktools_dev_021`, `geoktools_dev_023`)

---

## Query Template

```text
For {region_name}, {state_name} (based on its administrative boundary), what is the projected water stress {metric_type} in {year} under the {scenario} scenario? {metric_type_cap}: __
```

---

## Parameter Space (Sampled per Instance)

| Parameter | Type | Example Value (from `geoktools_dev_015`) |
|---|---|---|
| `metric_type` | `str` | `score` |
| `metric_type_cap` | `str` | `Score` |
| `region_name` | `str` | `Omaha` |
| `region_type` | `str` | `city` |
| `scenario` | `str` | `SSP585` |
| `state_name` | `str` | `Nebraska` |
| `year` | `int` | `2030` |

---

## Reference Solver (Pseudocode)

```text
1. FETCH administrative boundary polygon for `{region_name}, {state_name}` via the Boundary tool.
2. QUERY Earth Engine `WRI/Aqueduct_Water_Risk/V4/future_annual` over the administrative polygon for target `{year}` and emissions `{scenario}`.
3. EXTRACT the spatial mean of the water stress score over the polygon (`score`).
4. MAP the score to a category:
   score < 1 → "Low (<10%)"; < 2 → "Low-medium (10-20%)"; < 3 → "Medium-high (20-40%)";
   < 4 → "High (40-80%)"; < 5 → "Extremely high (>80%)"; otherwise → "Arid and low water use".
5. RETURN `[score]` (unrounded) if `{metric_type}` is `score`, else `[category]`.
```

---

## Required Tools & External Data Sources

- Boundary Tool (administrative boundary polygons)
- Earth Engine Climate Risk Tool (WRI Aqueduct Water Risk v4)

---

## Example Instantiated Dev Case (`geoktools_dev_015`)

**Instantiated Query:**
> Respond with just a JSON list of values for filling in the blanks, with quotes around strings and no quotes around numeric values. If there is more than one possible answer, use the following tie-breaking rules: for strings, provide the lexicographically smallest value; for numbers, provide the smallest numeric value. For Omaha, Nebraska (based on its administrative boundary), what is the projected water stress score in 2030 under the SSP585 scenario? Score: __

**Golden Answer:**
```json
[0.120176445]
```
