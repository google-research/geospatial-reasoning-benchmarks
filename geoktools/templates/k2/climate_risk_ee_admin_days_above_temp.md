# Earth Engine Climate Risk: Projected Change in Days Above Temperature Threshold (Admin Boundary)

- **Template ID:** `k2_climate_risk_ee_admin_days_above_temp`
- **Tool Complexity Level:** `K=2`
- **Dev Set Instances:** 5 (`geoktools_dev_036`, `geoktools_dev_039`, `geoktools_dev_042`, `geoktools_dev_048`, `geoktools_dev_052`)

---

## Query Template

```text
For {region_name}, {state_name} (based on its administrative boundary), what is the projected difference in the number of days above {threshold} between {year1} and {year2}? Change in Days Above {threshold}C: __
```

---

## Parameter Space (Sampled per Instance)

| Parameter | Type | Example Value (from `geoktools_dev_036`) |
|---|---|---|
| `region_name` | `str` | `New York` |
| `region_type` | `str` | `city` |
| `state_name` | `str` | `New York` |
| `threshold` | `int` | `40` |
| `year1` | `int` | `2030` |
| `year2` | `int` | `2050` |

---

## Reference Solver (Pseudocode)

```text
1. FETCH administrative boundary polygon for `{region_name}, {state_name}` via the Boundary tool.
2. QUERY Earth Engine `NASA/GDDP-CMIP6` ensemble projections over the polygon for `{year1}` and `{year2}` to count annual days where daily maximum temperature exceeds `{threshold}` °C.
3. COMPUTE `diff = days_above_threshold(year2) - days_above_threshold(year1)`.
4. RETURN `[diff]` (unrounded).
```

---

## Required Tools & External Data Sources

- Boundary Tool (administrative boundary polygons)
- Earth Engine Climate Risk Tool (NASA GDDP-CMIP6 temperature projections)

---

## Example Instantiated Dev Case (`geoktools_dev_036`)

**Instantiated Query:**
> Respond with just a JSON list of values for filling in the blanks, with quotes around strings and no quotes around numeric values. If there is more than one possible answer, use the following tie-breaking rules: for strings, provide the lexicographically smallest value; for numbers, provide the smallest numeric value. For New York, New York (based on its administrative boundary), what is the projected difference in the number of days above 40 between 2030 and 2050? Change in Days Above 40C: __

**Golden Answer:**
```json
[0]
```
