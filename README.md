# EpiScope
**A Big Data Surveillance, Forecasting and Response-Planning Platform for Bangladesh**

Course: CSE 4345 — Big Data Analytics | Spring 2026  
Institution: Department of CSE, Premier University, Chittagong

## Group
| Name | Student ID | Primary responsibility |
|---|---|---|
| Pritum Kumar Shill |  | Data generator, PySpark ingestion, lakehouse, data quality, and end-to-end live system deployment/integration |
| Rajesh Das Joy |  | Outbreak detection, forecasting and resource allocation |
| Sajid Bin Kamal |  | D3 dashboard, testing and documentation |

## Live dashboard

- **Website:** https://episcope.pages.dev/
- **API:** https://episcope-63hk.onrender.com/
- **Health check:** https://episcope-63hk.onrender.com/health

The hosted dashboard is served from `site/index.html` and retrieves its analytics from the API. The current deployment uses synthetic, aggregated demonstration data. It is an academic prototype—not an official Bangladesh public-health surveillance service.

**End-to-end live deployment:** The complete EpiScope academic workflow is published as a live web application, connecting the hosted dashboard to the API and its analytics outputs. The deployed experience brings together the data-generation and processing work, lakehouse/analytics pipeline, and dashboard visualizations in one accessible project.

**Availability note:** The API is hosted on a free service tier and may take time to respond after periods of inactivity. A delayed first response does not necessarily mean the dashboard is broken.

## What this repository contains
- Deterministic, configurable synthetic Bangladesh encounter-data generator.
- PySpark batch pipeline with Bronze, Silver, Gold and quarantine outputs.
- Data-quality checks, pseudonymization and small-cell suppression helper.
- District/disease weekly surveillance analytics, EARS-style alerting and seasonal-naive forecast baseline.
- A transparent resource-allocation baseline with budget and equity constraints.
- D3.js dashboard with map-like district ranking, weekly trend, seasonal heatmap, resource allocation and alert table.
- Tests and report/policy-brief templates.

> **Important:** The included data are synthetic. This is an academic prototype, not a clinical or operational public-health system. Do not use it to make real patient-care or emergency-allocation decisions.

## Quick start (small demo)
Requires Python 3.10+, Java 11/17 for Spark, and a working internet connection only if installing dependencies for the first time.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt

python generator/generate.py --output data/raw/encounters.csv --rows 100000 --seed 4345
python pipeline/run_pipeline.py --input data/raw/encounters.csv --output data/lake
python analytics/run_analytics.py --gold data/lake/gold --output data/analytics
```

Open `dashboard/index.html` using a local web server (browser fetch requests generally do not work from `file://`):
```bash
python -m http.server 8000
```
Then visit `http://localhost:8000/dashboard/`.

## Scale experiments
The assignment scale factor is supported by the generator:
```bash
python generator/generate.py --output data/raw/sf025.csv --scale 0.25 --seed 4345
python generator/generate.py --output data/raw/sf050.csv --scale 0.50 --seed 4345
python generator/generate.py --output data/raw/sf100.csv --scale 1.00 --seed 4345
```
At SF=1, the target is at least 25 million encounter rows. Start with SF=0.01 or `--rows 100000` to validate the environment. Runtime depends on hardware and has **not** been benchmarked by this repository generator. Record actual elapsed time, RAM, Spark version and machine specs in `docs/experiment-log.md`; do not invent measurements.

## Incremental load / idempotency demonstration
Generate a second batch with a different seed and a later date window, then run:
```bash
python pipeline/run_pipeline.py --input data/raw/new_batch.csv --output data/lake --batch-id batch_2026_11_02
```
The pipeline writes batch-specific immutable Bronze data. Silver/Gold outputs are overwritten as a recomputed snapshot in this starter implementation. For a production-grade incremental merge, use Delta Lake `MERGE` or Iceberg upserts; see `docs/architecture.md`.

## Data privacy and limitations
- `patient_id` exists only in synthetic raw Bronze data. Silver stores a salted SHA-256 pseudonym (`patient_hash`) and removes the original identifier.
- Dashboard aggregates suppress counts from 1 through 4. Suppression alone does not guarantee protection against differencing; combine complementary suppression and role-based access before real deployment.
- The sample forecast is a seasonal-naive baseline, not a validated epidemiological model. Forecast intervals are simple illustrative ranges.
- The optimizer is a transparent greedy baseline; use a vetted MILP solver and validate transport/equity constraints before operational use.
- Geographic boundaries/population/weather inputs are not bundled. Replace synthetic/reference inputs with properly licensed sources and document provenance before claiming integration of S1-S3.

## Requirement traceability
See `docs/requirement-traceability.md` for assignment requirement status and evidence. `docs/experiment-log.md` is intentionally blank until experiments are actually run.

## Deployment and integration
The live release connects the deployed dashboard, API endpoints, and analytics data into one end-to-end academic prototype. The weekly disease trend shown online uses the report-aligned analytics output. All displayed data remain synthetic and illustrative; this deployment is not intended for real-world clinical or public-health operational decisions.

## AI use disclosure
Complete `AI_USAGE.md` with the tools, prompts, generated sections, and human review performed by each member. Verify every generated code path before submission.
