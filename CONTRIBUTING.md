# Contributing to Geospatial Reasoning Benchmarks

We welcome bug reports, dataset grounding notes, and improvements to the scoring module, the template specifications and documentation!

## Reporting Issues
- If you identify an upstream API schema change affecting a `GeoKTools` template or an external catalog change affecting a `GeoExpertQueries` dataset reference, please open an issue specifying the `query_id` or `template_id`.
- Note that the held-out test splits (`210` GeoKTools queries and `76` GeoExpertQueries) are kept private to prevent benchmark contamination.

## Code changes
- Run the unit tests from the repository root: `pip install -r geoktools/scoring/requirements.txt && python -m unittest discover -s tests` (no network or API key needed).
- Scoring changes (`geoktools/scoring/`, `geoexpertqueries/autorater/`) that alter scores are breaking changes: bump the benchmark `version` and add a changelog entry to `docs/PROVENANCE.md §5`.

## Contributor License Agreement
Contributions to this project must be accompanied by a Google Contributor License Agreement (CLA). Visit https://cla.developers.google.com/ to view your current agreements or sign a new one.
