# 4-Tool Synthesis: POI Centroid Distance Filtering + ERA5-Land Weather Ranking + Data Commons Demographics

- **Template ID:** `k4_weather_location_places_dc_centroid_distance`
- **Tool Complexity Level:** `K=4`
- **Dev Set Instances:** 5 (`geoktools_dev_024`, `geoktools_dev_025`, `geoktools_dev_027`, `geoktools_dev_028`, `geoktools_dev_031`)

---

## Query Template

```text
How many {region_type_plural} in {parent_region_str} have all their {entity} located more than {distance} meters from the {region_type}'s geographic center? Among those {region_type_plural}, which one experienced the highest {aggregation} daily {weather_type} in {weather_unit} on {date_string}? At any given time, the {weather_type} value experienced by a region is the average of all the recorded values within that region. Report the count of qualifying {region_type_plural}, the winning {region_type}, its {aggregation} daily {weather_type} (rounded to 2 decimal places), the number of {entity} in it, and its {dc_stat_string} as of {year}. Count of {region_type_plural}: __, {region_type_cap}: __, {aggregation_cap} daily {weather_type} (rounded to 2 decimal places): __, {entity_cap}: __, {dc_stat_string_cap}: __
```

---

## Parameter Space (Sampled per Instance)

| Parameter | Type | Example Value (from `geoktools_dev_024`) |
|---|---|---|
| `aggregation` | `str` | `average` |
| `aggregation_cap` | `str` | `Average` |
| `country_code_iso` | `str` | `US` |
| `date_string` | `str` | `February 3, 2023` |
| `dc_stat` | `str` | `Count_Household_NoInternetAccess` |
| `dc_stat_string` | `str` | `number of households without internet` |
| `dc_stat_string_cap` | `str` | `Number of households without internet` |
| `distance` | `int` | `1500` |
| `ee_dataset_band` | `str` | `temperature_2m` |
| `ee_dataset_name` | `str` | `ECMWF/ERA5_LAND/DAILY_AGGR` |
| `entity` | `str` | `gas stations` |
| `entity_cap` | `str` | `Gas stations` |
| `grandparent_region` | `str` | `Washington` |
| `parent_region` | `str` | `Benton County` |
| `parent_region_str` | `str` | `Benton County, Washington` |
| `parent_region_type` | `str` | `county` |
| `region_type` | `str` | `postal code` |
| `region_type_cap` | `str` | `Postal code` |
| `region_type_plural` | `str` | `postal codes` |
| `tool_end_date` | `str` | `2023-02-04` |
| `tool_region_type` | `str` | `us_postal_code` |
| `tool_start_date` | `str` | `2023-02-03` |
| `weather_type` | `str` | `temperature` |
| `weather_unit` | `str` | `Kelvin` |
| `year` | `int` | `2022` |

---

## Reference Solver (Pseudocode)

```text
1. FETCH administrative boundary polygons and compute geographic centers (centroids) for all `{region_type_plural}` in `{parent_region_str}`.
2. QUERY POI data for all `{entity}` locations within each `{region_type}` and compute distance (in meters, AEQD projection) from each POI to its `{region_type}`'s geographic center.
3. FILTER to `qualifying_regions` that have at least one `{entity}` AND where ALL `{entity}` in that region are at distance `> {distance}` meters from the geographic center.
4. FOR EACH region in `qualifying_regions`, query Earth Engine `ECMWF/ERA5_LAND` on `{date_string}` to compute `{aggregation}` daily `{weather_type}` (in `{weather_unit}`).
5. SELECT `winning_region` with the highest `{aggregation}` daily `{weather_type}`.
6. QUERY Data Commons for `{dc_stat_string}` (`{dc_stat}`) as of `{year}` for `winning_region`.
7. RETURN `[len(qualifying_regions), winning_region_name, round(max_weather_val, 2), entity_count_in_winner, dc_stat_value]`.
```

---

## Required Tools & External Data Sources

- Boundary Tool (administrative boundary polygons & AEQD geographic centers)
- POI Tool (POI point locations per subregion)
- Earth Engine Historical Weather Tool (`ECMWF/ERA5_LAND` spatial mean reductions)
- Data Commons API (`api.datacommons.org/v2/observation`)

---

## Example Instantiated Dev Case (`geoktools_dev_024`)

**Instantiated Query:**
> Respond with just a JSON list of values for filling in the blanks, with quotes around strings and no quotes around numeric values. If there is more than one possible answer, use the following tie-breaking rules: for strings, provide the lexicographically smallest value; for numbers, provide the smallest numeric value. How many postal codes in Benton County, Washington have all their gas stations located more than 1500 meters from the postal code's geographic center? Among those postal codes, which one experienced the highest average daily temperature in Kelvin on February 3, 2023? At any given time, the temperature value experienced by a region is the average of all the recorded values within that region. Report the count of qualifying postal codes, the winning postal code, its average daily temperature (rounded to 2 decimal places), the number of gas stations in it, and its number of households without internet as of 2022. Count of postal codes: __, Postal code: __, Average daily temperature (rounded to 2 decimal places): __, Gas stations: __, Number of households without internet: __

**Golden Answer:**
```json
[5, "99337", 273.17, 9, 511]
```
