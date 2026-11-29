# EpiScope

**A Big Data Disease Surveillance, Forecasting and Response-Planning Academic Prototype for Bangladesh**

Course: CSE 4345 — Big Data Analytics | Spring 2026  
Institution: Department of CSE, Premier University, Chittagong

## Collaborators

| Name | GitHub profile | Primary responsibility |
|---|---|---|
| Pritum Kumar Shill | [@pritum120753](https://github.com/pritum120753) | Data generator, PySpark ingestion, lakehouse, data quality, and end-to-end live system deployment/integration |
| Rajesh Das Joy | [@RajeshDas57](https://github.com/RajeshDas57) | Outbreak detection, forecasting and resource allocation |
| Mohammad Sajid Bin Kamal | [@mdsajidbin](https://github.com/mdsajidbin) | D3 dashboard, testing and documentation |

## Course Advisor

[Rokan Uddin Faruqui](https://github.com/rufaruqui)

## Live application

- **Dashboard:** https://episcope.pages.dev/
- **API base URL:** https://episcope-63hk.onrender.com/
- **Health check:** https://episcope-63hk.onrender.com/health
- **API status:** https://episcope-63hk.onrender.com/api/v1/status
- **Interactive API docs:** https://episcope-63hk.onrender.com/docs

The deployed website is served from `site/index.html` by Cloudflare Pages. It retrieves precomputed analytics JSON through the FastAPI service. The Render API serves these published artifacts; it does **not** run the full PySpark generator-to-lakehouse pipeline on every web request or continuously ingest new surveillance records.

### Deployment architecture

```text
Synthetic data generator
        |
        v
PySpark batch pipeline
(Bronze -> Silver -> Gold + quarantine)
        |
        v
Analytics batch jobs
(alerts, forecasts, weekly trends, allocation)
        |
        v
Published analytics JSON artifacts
        |
        v
FastAPI on Render <---- Cloudflare Pages dashboard
```

The data-generation, Spark processing and analytics stages are batch workflows. The hosted dashboard and API are live, but the complete pipeline is not a continuously running or automatically scheduled production ingestion service.

**Hosting note:** The API uses a free Render service tier and may sleep when idle. The first request after inactivity can take longer while the service wakes.

## Features

- Configurable, deterministic synthetic Bangladesh encounter-data generator.
- PySpark batch processing with Bronze, Silver, Gold and quarantine outputs.
- Data validation, duplicate handling, patient pseudonymization and age bands.
- District/disease weekly analytics and EARS-style, CUSUM and Farrington-style alert approximations.
- Seasonal-naive forecast baseline and rolling one-step backtest metrics.
- Illustrative district resource-allocation baseline with budget and equity-floor parameters.
- D3.js dashboard views for district mapping/ranking, weekly trends, seasonal preparedness, alerts and allocation.
- Automated tests and GitHub Actions continuous integration for the test suite.

## Repository layout

| Path | Purpose |
|---|---|
| `generator/` | Synthetic encounter-data generation |
| `pipeline/` | PySpark Bronze/Silver/Gold and quarantine batch pipeline |
| `analytics/` | Alert, forecast, backtest, weekly-trend and allocation analytics |
| `app.py` | FastAPI read-only analytics API |
| `site/` | Cloudflare Pages deployed website |
| `dashboard/` | Standalone dashboard copy for local development |
| `data/analytics/` | Small published synthetic analytics artifacts used by the hosted API |
| `data/geo/` | Simplified Bangladesh district GeoJSON |
| `tests/` | Automated tests |
| `docs/` | Architecture, benchmarks, report and requirement traceability |

## Quick start: run the batch pipeline locally

### Requirements

- Python 3.11.18 (pinned in `.python-version` and used by CI and Render)
- Java 11 or 17 for Apache Spark
- Dependencies from `requirements.txt`

### Setup

```bash
python -m venv .venv
# Windows PowerShell:
.venv\\Scripts\\Activate.ps1
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

### Environment configuration

See [`.env.example`](.env.example) for the environment variables recognized by the pipeline and API.

The application does not automatically load a local `.env` file. Set variables in your shell or hosting provider's environment settings. Do not commit real secret values. The batch pipeline requires `EPISCOPE_HASH_SALT` (at least 32 characters) or an explicit `--salt` value; there is no built-in fallback. Generate a unique high-entropy secret and keep it outside Git. For Windows PowerShell, set it for the current session with `$env:EPISCOPE_HASH_SALT = "your-generated-secret-of-32-or-more-characters"`; on macOS/Linux, use `export EPISCOPE_HASH_SALT=...`. EpiScope's current repository and hosted artifacts remain a synthetic academic prototype.

### Generate a small synthetic dataset

```bash
python generator/generate.py --output data/raw/encounters.csv --rows 100000 --seed 4345
```

### Run the PySpark pipeline and analytics

```bash
python pipeline/run_pipeline.py --input data/raw/encounters.csv --output data/lake --batch-id demo-001
python analytics/run_analytics.py --gold data/lake/gold --output data/analytics-local
```

Both Spark commands accept `--master` to select a Spark deployment target. You can also set `SPARK_MASTER` in the shell or hosting environment; the defaults remain local mode for reproducible development. For example, use `--master 'local[*]'` to use all local CPU cores, or provide your cluster's Spark master URL when running in an appropriately configured environment.

The pipeline writes local batch outputs. The API deployment does not automatically execute these commands. Publish reviewed analytics artifacts through the deployment process when updating the hosted demo.

### View a dashboard locally

For the deployed website version, serve `site/` using a local static server:

```bash
python -m http.server 8000 --directory site
```

Then open `http://localhost:8000/`. The site uses the hosted API by default. The `dashboard/` directory contains the standalone dashboard copy and may require its data/API paths to be configured for the environment in which it is served.

## Scale experiments

The generator supports a scale factor; SF=1 targets 25 million rows:

```bash
python generator/generate.py --output data/raw/sf025.csv --scale 0.25 --seed 4345
python generator/generate.py --output data/raw/sf050.csv --scale 0.50 --seed 4345
python generator/generate.py --output data/raw/sf100.csv --scale 1.00 --seed 4345
```

Runtime depends on hardware. See `docs/benchmark_results.md` for the recorded local Windows/Spark measurements and their limitations. Do not interpret local[2] results as distributed-cluster performance.

## Data, privacy and limitations

- **Synthetic data only:** the hosted artifacts are synthetic demonstration data, not observed or official Bangladesh health statistics.
- **Not operational:** this academic prototype is not a clinical tool, official surveillance service or emergency-response system. Do not use it for patient care or real-world resource allocation.
- **Incidence rates:** `cases_per_100k` is a placeholder until verified district population denominators are joined.
- **Forecasting:** the current forecast is a naive persistence/seasonal baseline, not a validated epidemiological model. Weather covariates are synthetic proxies.
- **Outbreak detection:** EARS-style, CUSUM and Farrington-style outputs are simplified approximations, not validated implementations of the full published methods.
- **Allocation:** the current allocation is an illustrative greedy baseline, not a validated optimization solver.
- **Privacy:** synthetic patient identifiers are pseudonymized in Silver. Hashing alone is not a guarantee of anonymity; apply a secret salt and formal privacy review before any real data use.
- **Batch processing:** Silver/Gold processing is not a streaming pipeline. Kafka/Structured Streaming, production orchestration, authentication and role-based access are not currently deployed.
- **External data:** live administrative boundaries, population denominators, weather feeds, DHIS2, facility registries and inventory feeds are not integrated.

## Tests and continuous integration

Run the local test suite with:

```bash
pip install -r requirements-dev.txt
pytest -q
```

GitHub Actions runs the test suite on pushes and pull requests to `main`. The CI suite validates repository contracts and helper behavior; it is not a substitute for a full Spark-scale integration or performance run.

## Documentation

- [Architecture](docs/architecture.md)
- [Requirement traceability](docs/requirement-traceability.md)
- [Benchmark results](docs/benchmark_results.md)
- [Experiment log](docs/experiment-log.md)
- [IEEE-format academic final report](docs/EpiScope_IEEE_Final_Report.pdf)

## License and third-party materials

Original EpiScope source code authored by the project team is released under the [MIT License](LICENSE). The MIT grant does not relicense third-party packages or datasets. Bangladesh ADM2 district-boundary attribution and its separate CC BY 3.0 IGO terms are documented in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and the visible dashboard map credit. The [IEEE-format academic final report](docs/EpiScope_IEEE_Final_Report.pdf) is retained in `docs/` as a project document. It is **not** covered by the MIT source-code license; reuse of any third-party figures, datasets, quotations or other embedded material remains subject to the original rights and terms. The PowerPoint presentation remains excluded pending separate redistribution review.

**Public-release caveat:** the PDF is intentionally retained. The PowerPoint presentation remains in older branch and commit history until the documented all-refs history purge is completed. Do not make this repository public before the presentation purge, full-history security scan, and human review of the report's embedded materials are complete.

## Data attribution

Bangladesh district boundaries are represented by a 64-feature simplified ADM2 GeoJSON using `ADM2_EN` and `ADM2_PCODE`. Source metadata: geoBoundaries gbOpen Bangladesh ADM2, boundary ID `BGD-ADM2-16705992`, underlying sources Bangladesh Bureau of Statistics (BBS) and OCHA ROAP, represented year 2020, CC BY 3.0 IGO. See [third-party notices](THIRD_PARTY_NOTICES.md) for the attribution and source links. The repository copy is not claimed to be byte-for-byte identical to the current upstream download.

## Contributing and project policies

- [Contributing guide](CONTRIBUTING.md)
- [Code of Conduct](CODE_OF_CONDUCT.md)
- [Security policy](SECURITY.md)
- [Changelog](CHANGELOG.md)

Please follow these policies when proposing changes or reporting issues.
