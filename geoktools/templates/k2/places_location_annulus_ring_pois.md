# POIs + Location: POIs Inside Concentric Annulus Ring Around Regional Center

- **Template ID:** `k2_places_location_annulus_ring_pois`
- **Tool Complexity Level:** `K=2`
- **Dev Set Instances:** 3 (`geoktools_dev_082`, `geoktools_dev_083`, `geoktools_dev_084`)

---

## Query Template

```text
How many {entity} in {parent_region} are located in the ring between the circle with R={buffer_size}km and the circle with R={outer_radius}km around the geographic center of {parent_region}? Of those, which one is the farthest away from the ring's center? Count of {entity}: __, Farthest away {entity_singular}: __, Distance of farthest away {entity_singular} [meters] (0.00): __
```

---

## Parameter Space (Sampled per Instance)

| Parameter | Type | Example Value (from `geoktools_dev_082`) |
|---|---|---|
| `buffer_size` | `int` | `5` |
| `country_code_iso` | `str` | `US` |
| `distance` | `int` | `1500` |
| `entity` | `str` | `libraries` |
| `entity_cap` | `str` | `Libraries` |
| `entity_singular` | `str` | `library` |
| `outer_radius` | `float` | `6.5` |
| `parent_region` | `str` | `Rhode Island` |
| `parent_region_repeat` | `str` | `Rhode Island` |
| `parent_region_type` | `str` | `state` |
| `region_type` | `str` | `postal code` |
| `region_type_cap` | `str` | `Postal code` |
| `region_type_plural` | `str` | `postal codes` |
| `tool_parent_region_type` | `str` | `region` |
| `tool_region_type` | `str` | `us_postal_code` |

---

## Reference Solver (Pseudocode)

```text
1. FETCH administrative polygon of `{parent_region}` and compute its geographic centroid `C` in Azimuthal Equidistant (AEQD) projection.
2. QUERY all `{entity}` instances within `{parent_region}` from POI data and extract their point coordinates.
3. COMPUTE geodesic/AEQD distance `d(p, C)` (in meters) from each POI `p` to centroid `C`.
4. FILTER POIs where `buffer_size * 1000 <= d(p, C) <= outer_radius * 1000`.
5. IDENTIFY the POI in the ring with maximum distance `d(p, C)` and RETURN `[ring_poi_count, farthest_poi_name, round(max_distance_m, 2)]`.
```

---

## Required Tools & External Data Sources

- Boundary Tool (administrative boundary polygons, AEQD centroid & buffer computation)
- POI Tool (POI names and point locations)

---

## Example Instantiated Dev Case (`geoktools_dev_082`)

**Instantiated Query:**
> Respond with just a JSON list of values for filling in the blanks, with quotes around strings and no quotes around numeric values. If there is more than one possible answer, use the following tie-breaking rules: for strings, provide the lexicographically smallest value; for numbers, provide the smallest numeric value. How many libraries in Rhode Island are located in the ring between the circle with R=5km and the circle with R=6.5km around the geographic center of Rhode Island? Of those, which one is the farthest away from the ring's center? Count of libraries: __, Farthest away library: __, Distance of farthest away library [meters] (0.00): __

**Golden Answer:**
```json
[2, "North Kingstown Free Library", 6318.99]
```
