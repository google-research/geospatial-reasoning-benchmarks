# GeoKTools Query Templates & Reference Solvers (`19` Templates)

## Note on Template Count

The `GeoKTools` development set uses **19 question templates** (`K=1`: 2, `K=2`: 13, `K=3`: 2, `K=4`: 2).
`k2/places_dc_superlative_state_variant.md` (1 case, marked ⚠️) records an earlier wording of the `k2/places_dc_superlative_substate.md` template string (3 cases) without `"in {parent_region}"`. Its query still names the parent region and the solver is the same; it is counted separately because the stored template string differs.

Each Markdown page is the specification of one template: the question template, parameter space and reference pseudocode for the golden answer, with the data sources it reads. Cases link to pages through `template_id` in `dev_queries.json`.

"Boundary Tool" and "POI Tool" are generic capabilities: any source of administrative boundaries or points of interest can be used. The golden answers were computed with the sources listed in the top-level [README](../../README.md) ("Data Attribution & Terms"); other sources (for example OpenStreetMap for POIs) can give different values.

## Template Index by Tool Complexity (K)

### K = 1 (2 Templates, 10 Queries)
1. [`k1/location_extreme_coordinate.md`](k1/location_extreme_coordinate.md) (5 queries)
2. [`k1/datacommons_variable_ratio.md`](k1/datacommons_variable_ratio.md) (5 queries)

### K = 2 (13 Templates, 50 Queries)
3. [`k2/climate_risk_ee_admin_days_above_temp.md`](k2/climate_risk_ee_admin_days_above_temp.md) (5 queries)
4. [`k2/climate_risk_ee_admin_water_stress.md`](k2/climate_risk_ee_admin_water_stress.md) (5 queries)
5. [`k2/climate_risk_buffer_temp_diff.md`](k2/climate_risk_buffer_temp_diff.md) (4 queries)
6. [`k2/climate_risk_buffer_water_stress.md`](k2/climate_risk_buffer_water_stress.md) (4 queries)
7. [`k2/climate_risk_city_buffer_water_stress_diff.md`](k2/climate_risk_city_buffer_water_stress_diff.md) (3 queries)
8. [`k2/flood_forecast_inundation_area_pct.md`](k2/flood_forecast_inundation_area_pct.md) (3 queries)
9. [`k2/places_dc_ratio_and_poi_count.md`](k2/places_dc_ratio_and_poi_count.md) (5 queries)
10. [`k2/places_dc_superlative_substate.md`](k2/places_dc_superlative_substate.md) (3 queries)
11. ⚠️ [`k2/places_dc_superlative_state_variant.md`](k2/places_dc_superlative_state_variant.md) [earlier wording of 10] (1 query)
12. [`k2/places_dc_stat_to_poi_ratio.md`](k2/places_dc_stat_to_poi_ratio.md) (4 queries)
13. [`k2/places_location_poi_pair_ratio.md`](k2/places_location_poi_pair_ratio.md) (5 queries)
14. [`k2/places_location_poi_density_comparison.md`](k2/places_location_poi_density_comparison.md) (5 queries)
15. [`k2/places_location_annulus_ring_pois.md`](k2/places_location_annulus_ring_pois.md) (3 queries)

### K = 3 (2 Templates, 15 Queries)
16. [`k3/historical_weather_location_places_isolation.md`](k3/historical_weather_location_places_isolation.md) (10 queries)
17. [`k3/places_dc_location_farthest_from_landmark.md`](k3/places_dc_location_farthest_from_landmark.md) (5 queries)

### K = 4 (2 Templates, 10 Queries)
18. [`k4/weather_location_places_dc_centroid_distance.md`](k4/weather_location_places_dc_centroid_distance.md) (5 queries)
19. [`k4/weather_location_places_dc_poi_extremes_distance.md`](k4/weather_location_places_dc_poi_extremes_distance.md) (5 queries)
