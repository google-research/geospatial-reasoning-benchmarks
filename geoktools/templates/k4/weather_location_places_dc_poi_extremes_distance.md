# 4-Tool Synthesis: Point-Level POI Weather Extremes, Tie-Breaking Geodesic Distance, and Regional Demographics

- **Template ID:** `k4_weather_location_places_dc_poi_extremes_distance`
- **Tool Complexity Level:** `K=4`
- **Dev Set Instances:** 5 (`geoktools_dev_047`, `geoktools_dev_051`, `geoktools_dev_055`, `geoktools_dev_057`, `geoktools_dev_060`)

---

## Query Template

```text
In {specific_region}, {parent_region}, find the {entity_singular} with the highest {weather_type_string} (in {weather_unit}) and the {entity_singular} with the lowest {weather_type_string} (in {weather_unit}) on {date_string}. Treat each {entity_singular} as a point location for weather lookups. If multiple {entity} tie for the highest (or lowest), select the one farthest from the geographic center of {specific_region}. Calculate the distance between them in km. Also report the {dc_stat_string} for {specific_region} as of {year} and the total population as of {year}. {entity_singular_cap} with highest {weather_type_string}: __, Highest {weather_type_string} (in {weather_unit}, rounded to 4 decimal places): __, {entity_singular_cap} with lowest {weather_type_string}: __, Lowest {weather_type_string} (in {weather_unit}, rounded to 4 decimal places): __, Distance (km, rounded to 2 decimal places): __, {dc_stat_string_cap}: __, Total population: __
```

---

## Parameter Space (Sampled per Instance)

| Parameter | Type | Example Value (from `geoktools_dev_047`) |
|---|---|---|
| `country_code_iso` | `str` | `US` |
| `date_string` | `str` | `January 6, 2023` |
| `dc_stat` | `str` | `Count_Person_NAICSManufacturing` |
| `dc_stat_string` | `str` | `number of people working in manufacturing` |
| `dc_stat_string_cap` | `str` | `Number of people working in manufacturing` |
| `ee_dataset_band` | `str` | `temperature_2m` |
| `ee_dataset_name` | `str` | `ECMWF/ERA5_LAND/DAILY_AGGR` |
| `entity` | `str` | `chinese restaurants` |
| `entity_cap` | `str` | `Chinese restaurants` |
| `entity_singular` | `str` | `chinese restaurant` |
| `entity_singular_cap` | `str` | `Chinese restaurant` |
| `parent_region` | `str` | `Kentucky` |
| `region_type` | `str` | `county` |
| `specific_region` | `str` | `Pike County` |
| `specific_region_str` | `str` | `Pike County, Kentucky` |
| `tool_end_date` | `str` | `2023-01-07` |
| `tool_region_type` | `str` | `county` |
| `tool_start_date` | `str` | `2023-01-06` |
| `weather_type` | `str` | `temperature` |
| `weather_type_string` | `str` | `average temperature` |
| `weather_unit` | `str` | `Kelvin` |
| `year` | `int` | `2021` |

---

## Reference Solver (Pseudocode)

```text
1. FETCH boundary polygon and geographic center `C` of `{specific_region}, {parent_region}` via Boundary tool.
2. QUERY POI data for all `{entity}` POIs inside `{specific_region}` and retrieve their point coordinates `(lat, lon)`.
3. SAMPLE Earth Engine `ECMWF/ERA5_LAND` at each POI's point location on `{date_string}` to obtain `{weather_type_string}` in `{weather_unit}`.
4. FIND `poi_max` (highest weather value) and `poi_min` (lowest weather value), breaking ties by selecting the POI with the largest distance to regional center `C`.
5. COMPUTE geodesic distance `dist_km` (in kilometers, rounded to 2 decimal places) between `poi_max` and `poi_min`.
6. QUERY Data Commons for `{dc_stat_string}` and total population (`Count_Person`) of `{specific_region}` as of `{year}`.
7. RETURN `[poi_max_name, round(max_val, 4), poi_min_name, round(min_val, 4), round(dist_km, 2), dc_stat_val, total_population]`.
```

---

## Required Tools & External Data Sources

- Boundary Tool (administrative boundary polygon & geographic center of `{specific_region}`)
- POI Tool (all `{entity}` POIs and point coordinates in `{specific_region}`)
- Earth Engine Historical Weather Tool (`ECMWF/ERA5_LAND` point-level sampling)
- Data Commons API (`api.datacommons.org/v2/observation` for `{dc_stat}` and `Count_Person`)

---

## Example Instantiated Dev Case (`geoktools_dev_047`)

**Instantiated Query:**
> Respond with just a JSON list of values for filling in the blanks, with quotes around strings and no quotes around numeric values. If there is more than one possible answer, use the following tie-breaking rules: for strings, provide the lexicographically smallest value; for numbers, provide the smallest numeric value. In Pike County, Kentucky, find the chinese restaurant with the highest average temperature (in Kelvin) and the chinese restaurant with the lowest average temperature (in Kelvin) on January 6, 2023. Treat each chinese restaurant as a point location for weather lookups. If multiple chinese restaurants tie for the highest (or lowest), select the one farthest from the geographic center of Pike County. Calculate the distance between them in km. Also report the number of people working in manufacturing for Pike County as of 2021 and the total population as of 2021. Chinese restaurant with highest average temperature: __, Highest average temperature (in Kelvin, rounded to 4 decimal places): __, Chinese restaurant with lowest average temperature: __, Lowest average temperature (in Kelvin, rounded to 4 decimal places): __, Distance (km, rounded to 2 decimal places): __, Number of people working in manufacturing: __, Total population: __

**Golden Answer:**
```json
["Peking Chinese Restaurant", 278.6696, "Peking Restaurant", 278.3624, 30.46, 1169, 58914]
```
