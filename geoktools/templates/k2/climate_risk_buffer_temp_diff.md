# Climate Risk: Projected Temperature Change Within Radial Buffer

- **Template ID:** `k2_climate_risk_buffer_temp_diff`
- **Tool Complexity Level:** `K=2`
- **Dev Set Instances:** 4 (`geoktools_dev_030`, `geoktools_dev_032`, `geoktools_dev_034`, `geoktools_dev_035`)

---

## Query Template

```text
For the center of {region_name}, {state_name} with a {radius_meters}m radius, What is the projected difference in the {temp_type} temperature between {year1} and {year2}? Change in {temp_type_cap} Temp (C): __
```

---

## Parameter Space (Sampled per Instance)

| Parameter | Type | Example Value (from `geoktools_dev_030`) |
|---|---|---|
| `radius_meters` | `int` | `338` |
| `region_name` | `str` | `Douglas County` |
| `state_name` | `str` | `Wisconsin` |
| `temp_type` | `str` | `maximum` |
| `temp_type_cap` | `str` | `Maximum` |
| `year1` | `int` | `2026` |
| `year2` | `int` | `2045` |

---

## Reference Solver (Pseudocode)

```text
1. RESOLVE the center point of `{region_name}, {state_name}` with a place-name lookup (POI data).
2. BUFFER the point by `{radius_meters}` meters (circular polygon).
3. FOR EACH year in (`{year1}`, `{year2}`):
   a. LOAD Earth Engine `NASA/GDDP-CMIP6` for that year under SSP5-8.5 (the question names no scenario; SSP5-8.5 is
      the default), excluding the models HadGEM3-GC31-MM, IITM-ESM, CESM2-WACCM and CESM2.
   b. FOR EACH remaining model, take the annual minimum of daily `tasmin` (minimum) or the annual maximum of daily
      `tasmax` (maximum), in Kelvin; then take the median across models.
   c. EXTRACT the spatial mean over the buffer at the CMIP6 grid scale (27,830 m). If the buffer covers no pixel
      center, use the value of the pixel that contains the buffer's centroid.
4. COMPUTE `change = temp(year2) - temp(year1)` (a difference in Kelvin equals a difference in °C).
5. RETURN `[round(change, 2)]`.
```

---

## Required Tools & External Data Sources

- POI Tool (center point of the named place)
- Earth Engine: NASA NEX-GDDP-CMIP6 daily temperature projections (`NASA/GDDP-CMIP6`)

---

## Example Instantiated Dev Case (`geoktools_dev_030`)

**Instantiated Query:**
> Respond with just a JSON list of values for filling in the blanks, with quotes around strings and no quotes around numeric values. If there is more than one possible answer, use the following tie-breaking rules: for strings, provide the lexicographically smallest value; for numbers, provide the smallest numeric value. For the center of Douglas County, Wisconsin with a 338m radius, What is the projected difference in the maximum temperature between 2026 and 2045? Change in Maximum Temp (C): __

**Golden Answer:**
```json
[1.52]
```
