# Flood Forecast: Percentage of State Area Under Flood Risk

- **Template ID:** `k2_flood_forecast_inundation_area_pct`
- **Tool Complexity Level:** `K=2`
- **Dev Set Instances:** 3 (`geoktools_dev_026`, `geoktools_dev_029`, `geoktools_dev_033`)

---

## Query Template

```text
As of {cutoff_date}, calculate the percentage of {state_name}{country_name_string}'s area that {flood_risk_area_string}, based on that day's predictions. Consider {gauge_confidence_string} predictions issued that day within that {state_type}. Round to two decimal places and reply only with the percentage value as a float (no percentage sign). Percentage (0.00%): __
```

---

## Parameter Space (Sampled per Instance)

| Parameter | Type | Example Value (from `geoktools_dev_026`) |
|---|---|---|
| `country_code_iso` | `str` | `GM` |
| `country_name` | `str` | `Gambia` |
| `country_name_string` | `str` | `, Gambia` |
| `cutoff_date` | `str` | `2025-08-18` |
| `flood_risk_area_string` | `str` | `should have been warned of upcoming floods` |
| `gauge_confidence_string` | `str` | `only high-confidence` |
| `include_low_confidence_gauges` | `bool` | `False` |
| `inundation_map_type` | `str` | `NOTIFICATION` |
| `region_type` | `str` | `state` |
| `severity_type` | `str` | `ANY` |
| `state_name` | `str` | `Central River` |
| `state_type` | `str` | `administrative region` |
| `tool_region_type` | `str` | `region` |

---

## Reference Solver (Pseudocode)

```text
1. FETCH administrative boundary polygon for `{state_name}` (`{country_name_string}`) via the Boundary tool and compute total state area in an equal-area projection.
2. QUERY Google Flood Forecasting API as of `{cutoff_date}` for active river gauges in `{state_name}` matching `{gauge_confidence_string}` confidence and retrieve inundation polygons matching `{flood_risk_area_string}`.
3. COMPUTE the spatial union of qualifying flood inundation polygons clipped to the state boundary.
4. CALCULATE `percentage = (inundated_area / state_area) * 100.0` and RETURN `[round(percentage, 2)]`.
```

---

## Required Tools & External Data Sources

- Boundary Tool (administrative boundary polygons)
- Google Flood Forecasting API (`gauges:searchGaugesByArea`, inundation polygons)

---

## Example Instantiated Dev Case (`geoktools_dev_026`)

**Instantiated Query:**
> Respond with just a JSON list of values for filling in the blanks, with quotes around strings and no quotes around numeric values. If there is more than one possible answer, use the following tie-breaking rules: for strings, provide the lexicographically smallest value; for numbers, provide the smallest numeric value. As of 2025-08-18, calculate the percentage of Central River, Gambia's area that should have been warned of upcoming floods, based on that day's predictions. Consider only high-confidence predictions issued that day within that administrative region. Round to two decimal places and reply only with the percentage value as a float (no percentage sign). Percentage (0.00%): __

**Golden Answer:**
```json
[0.97]
```
