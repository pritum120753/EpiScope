# Changelog

All notable project changes are documented here. This file records project-level changes; it does not replace commit history or experimental logs.

## [1.0.0] - Academic prototype baseline

- Added a deterministic synthetic encounter-data generator.
- Added a PySpark batch pipeline with Bronze, Silver, Gold, and quarantine outputs.
- Added prototype outbreak-alert, forecasting, backtesting, and illustrative allocation analytics.
- Added a FastAPI service for published synthetic analytics artifacts.
- Added D3.js dashboard views and Bangladesh district boundary visualization.
- Added project architecture, benchmark, requirement-traceability, and academic report documentation.

### Known limitations

- The hosted demonstration serves precomputed synthetic artifacts; it does not continuously run the complete data pipeline.
- Alerting methods are simplified approximations and are not validated for operational surveillance.
- Forecasting uses a baseline approach; further evaluation and uncertainty validation are required.
- Resource allocation is illustrative and is not an operational optimization recommendation.
- Official population denominators, verified live surveillance feeds, authentication, and streaming ingestion are not currently integrated.
