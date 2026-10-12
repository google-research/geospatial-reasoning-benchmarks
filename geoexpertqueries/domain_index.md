# GeoExpertQueries — Domain Taxonomy & Dev-Set Index (25 Queries)

## 1. Domain taxonomy and stratified allocation

The `101` audited expert prompts span **13 fine-grained domains**, grouped into the **4 domains** used in the Technical Report. The released dev split (`25`) and the held-out test split (`76`) were drawn approximately 1:3, stratified by domain.

| Domain | Fine-grained domains (dev count) | Clean-valid pool (`101`) | Released dev split (`25`) | Held-out test split (`76`) |
|---|---|---|---|---|
| **Natural Hazards & Crisis Resilience** | Crisis Resilience (4), Environment (4), Climate (2), Earth Observation (1), Agriculture (0 in dev) | 46 | **11** | 35 |
| **Public Health** | Health (5), Social Analytics (0 in dev) | 22 | **5** | 17 |
| **Site Selection & Urban Planning** | Site Selection (4), Urban Planning (4), Real Estate (0 in dev) | 27 | **8** | 19 |
| **Operational & Commercial Utilities** | Other (1), Energy (0 in dev), Supply Chain & Logistics (0 in dev), Retail (0 in dev) | 6 | **1** | 5 |
| **Total** | **13 fine-grained domains** | **101** | **25** | **76** |

Domain labels and counts follow the assignment behind the Technical Report's per-domain results. **Operational & Commercial Utilities** is a residual category: besides the Energy, Supply Chain & Logistics and Retail queries, it holds queries that carry no fine-grained label (shown as `Other`; one in dev, `geoexpert_dev_010`).

---

## 2. Per-Query Index

| Query ID | Domain | Fine-Grained Domain | Solvability Horizon | Query Preview |
|---|---|---|---|---|
| `geoexpert_dev_000` | Natural Hazards & Crisis Resilience | Environment | `beyond_current_toolset` | Calculate the water balance for Menindee Lakes for the 30-day period of November 1 to Novemb... |
| `geoexpert_dev_001` | Site Selection & Urban Planning | Urban Planning | `solvable` | Here is a sample registry of enrolled mobility-impaired beneficiaries in San Francisco:  ben... |
| `geoexpert_dev_002` | Public Health | Health | `beyond_current_toolset` | Evaluate the hypothesis that the surge in Rift Valley Fever in Kenya is statistically linked... |
| `geoexpert_dev_003` | Site Selection & Urban Planning | Site Selection | `solvable` | Is Willis Tower in Chicago, IL within a 10-minute walk of a major public transit corridor? |
| `geoexpert_dev_004` | Natural Hazards & Crisis Resilience | Climate | `solvable` | Provide a history of extreme temperature events for Riyadh, Saudi Arabia for the 5-year peri... |
| `geoexpert_dev_005` | Site Selection & Urban Planning | Site Selection | `beyond_current_toolset` | For the state of Rajasthan, India, rank the following 5 candidate solar development areas (e... |
| `geoexpert_dev_006` | Natural Hazards & Crisis Resilience | Crisis Resilience | `solvable` | Analyze Wet-Bulb Globe Temperature (WBGT) trends in Uttar Pradesh for the 2019-2023 period. ... |
| `geoexpert_dev_007` | Natural Hazards & Crisis Resilience | Environment | `solvable` | Assess the impact of the 2020 Orroral Valley bushfire on the Cotter River catchment. Interse... |
| `geoexpert_dev_008` | Public Health | Health | `solvable` | Assess the physical accessibility of emergency obstetric care in Sierra Leone by calculating... |
| `geoexpert_dev_009` | Natural Hazards & Crisis Resilience | Climate | `solvable` | For the state of Mato Grosso, Brazil, conduct a Climate Stress Test. Which sites face the hi... |
| `geoexpert_dev_010` | Operational & Commercial Utilities | Other | `beyond_current_toolset` | For the city of New Delhi, India, cluster these 20 selected sites into 3 geographic groups t... |
| `geoexpert_dev_011` | Natural Hazards & Crisis Resilience | Crisis Resilience | `beyond_current_toolset` | Compute a Market Access Index for the proposed refugee pilot sites in Ethiopia (at a radius ... |
| `geoexpert_dev_012` | Site Selection & Urban Planning | Site Selection | `solvable` | For Los Angeles County, count potential customers: Detect single-family homes with pools (hi... |
| `geoexpert_dev_013` | Site Selection & Urban Planning | Urban Planning | `solvable` | For the city of Buenos Aires, determine the 'Building Footprint' area vs. available land area. |
| `geoexpert_dev_014` | Site Selection & Urban Planning | Urban Planning | `beyond_current_toolset` | For the 10 most densely populated cities in the world, forecast their population density for... |
| `geoexpert_dev_015` | Public Health | Health | `beyond_current_toolset` | For the country of Niger, identify anomalous spikes in 'fever' search trends (Google Trends)... |
| `geoexpert_dev_016` | Natural Hazards & Crisis Resilience | Environment | `beyond_current_toolset` | For the Edward River at the Deniliquin monitoring station, investigate the sudden drop in Di... |
| `geoexpert_dev_017` | Natural Hazards & Crisis Resilience | Crisis Resilience | `beyond_current_toolset` | For the confluence of the Ohio and Mississippi Rivers, optimize the deployment of 5 mobile s... |
| `geoexpert_dev_018` | Public Health | Health | `beyond_current_toolset` | Predict Lassa Fever spillover probability in Nigeria's Edo, Ondo, and Bauchi states using Dy... |
| `geoexpert_dev_019` | Natural Hazards & Crisis Resilience | Earth Observation | `beyond_current_toolset` | For the city of Chicago, score neighborhood 'Curb Appeal': Classify this area as 'Dense Resi... |
| `geoexpert_dev_020` | Public Health | Health | `solvable` | Simulate the impact of a targeted ring vaccination campaign for Ebola in Uganda using Open B... |
| `geoexpert_dev_021` | Natural Hazards & Crisis Resilience | Environment | `beyond_current_toolset` | Synthesize a briefing note for the Environment Minister on the Great Barrier Reef lagoon wat... |
| `geoexpert_dev_022` | Site Selection & Urban Planning | Urban Planning | `beyond_current_toolset` | For the site located at 11 Lawson Rd SE, Leesburg, VA 20175, identify if road construction p... |
| `geoexpert_dev_023` | Site Selection & Urban Planning | Site Selection | `beyond_current_toolset` | For our computer store site at No P6, 90, Connaught Cir, Block P, Connaught Place, New Delhi... |
| `geoexpert_dev_024` | Natural Hazards & Crisis Resilience | Crisis Resilience | `beyond_current_toolset` | Using SAR Interferometry (InSAR) coherence change detection, estimate the structural damage ... |
