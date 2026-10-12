# Historical Weather + Location + POIs: Weather Extremes in Subregions Isolated from POIs

- **Template ID:** `k3_historical_weather_location_places_isolation`
- **Tool Complexity Level:** `K=3`
- **Dev Set Instances:** 10 (`geoktools_dev_037`, `geoktools_dev_038`, `geoktools_dev_041`, `geoktools_dev_043`, `geoktools_dev_045`, `geoktools_dev_046`, `geoktools_dev_050`, `geoktools_dev_054`, `geoktools_dev_056`, `geoktools_dev_059`)

---

## Query Template

```text
How many {region_type_plural} in {parent_region} are more than {distance} meters away from the nearest {entity_singular}? Of those, which {region_type} experienced on average the highest daily {weather_type_string} {time_span_string} (if no {region_type} meets the distance criteria, respond with 'None')? At any given time, the {weather_type_string} value experienced by a region is the average of all the recorded values within that region. Consider only {entity} in {parent_region}. Count of {region_type_plural}: __, {region_type_cap} with highest daily {weather_type_string}: __
```

---

## Parameter Space (Sampled per Instance)

| Parameter | Type | Example Value (from `geoktools_dev_037`) |
|---|---|---|
| `country_code_iso` | `str` | `US` |
| `distance` | `int` | `2380` |
| `ee_dataset_band` | `str` | `total_precipitation_sum` |
| `ee_dataset_name` | `str` | `ECMWF/ERA5_LAND/DAILY_AGGR` |
| `entity` | `str` | `EV charging stations` |
| `entity_singular` | `str` | `electric vehicle charging station` |
| `parent_region` | `str` | `Rhode Island` |
| `region_type` | `str` | `postal code` |
| `region_type_cap` | `str` | `Postal code` |
| `region_type_plural` | `str` | `postal codes` |
| `time_span_string` | `str` | `between January 7, 2023 (inclusive) and January...` |
| `tool_end_date` | `str` | `2023-01-16` |
| `tool_region_type` | `str` | `us_postal_code` |
| `tool_start_date` | `str` | `2023-01-07` |
| `weather_type` | `str` | `precipitation` |
| `weather_type_string` | `str` | `total precipitation` |

---

## Reference Solver (Pseudocode)

```text
1. FETCH polygons for all child `{region_type_plural}` in `{parent_region}` and retrieve all `{entity}` locations in `{parent_region}`.
2. FOR EACH child `{region_type}` polygon, compute the minimum distance (in meters, using AEQD projection) from the polygon boundary to the nearest `{entity_singular}` point.
3. FILTER to `qualifying_regions` where `min_distance > {distance}` meters.
4. IF `qualifying_regions` is empty, RETURN `[0, 'None']`.
5. FOR EACH region in `qualifying_regions`, query Earth Engine `ECMWF/ERA5_LAND` over `{tool_start_date}` to `{tool_end_date}` to compute the mean daily `{weather_type_string}`.
6. SELECT the qualifying region with the highest average daily `{weather_type_string}` and RETURN `[len(qualifying_regions), winning_region_name]`.
```

---

## Required Tools & External Data Sources

- Boundary Tool (administrative boundary polygons)
- POI Tool (POI point locations in `{parent_region}`)
- Earth Engine Historical Weather Tool (`ECMWF/ERA5_LAND` daily aggregations)

---

## Example Instantiated Dev Case (`geoktools_dev_037`)

**Instantiated Query:**
> Respond with just a JSON list of values for filling in the blanks, with quotes around strings and no quotes around numeric values. If there is more than one possible answer, use the following tie-breaking rules: for strings, provide the lexicographically smallest value; for numbers, provide the smallest numeric value. How many postal codes in Rhode Island are more than 2380 meters away from the nearest electric vehicle charging station? Of those, which postal code experienced on average the highest daily total precipitation between January 7, 2023 (inclusive) and January 16, 2023 (exclusive) (if no postal code meets the distance criteria, respond with 'None')? At any given time, the total precipitation value experienced by a region is the average of all the recorded values within that region. Consider only EV charging stations in Rhode Island. Count of postal codes: __, Postal code with highest daily total precipitation: __

**Golden Answer:**
```json
[15, "02837"]
```
