# Assignment requirement traceability (starter status)

Legend: **Implemented prototype** = code exists but must be run/tested; **Partial** = starter approach only; **Not implemented** = do not claim completion.

| Requirement | Status | Evidence / remaining work |
|---|---|---|
| ING-1 synthetic generator and Bronze ingestion metadata | Implemented prototype | `generator/generate.py`, `pipeline/run_pipeline.py`; add checksum manifest |
| ING-2 Spark heavy transforms | Implemented prototype | Spark pipeline and analytics scripts |
| ING-3 Parquet Bronze/Silver/Gold | Implemented prototype | Parquet writes; add catalog/Hive registration |
| ING-4 incremental idempotent loads and 21-day late data | Partial | batch-specific Bronze; Silver/Gold snapshot recompute; implement Delta/Iceberg MERGE |
| ING-5 MinIO/HDFS | Not implemented | Add object store deployment |
| ING-6 Kafka/Structured Streaming <5 min | Not implemented | Add streaming path and measure latency |
| DQ-1 >=12 automated quality rules + quarantine reason | Partial | core validity checks present; expand to >=12 individually named rules |
| DQ-2 quality dashboard | Not implemented | Export per-load metrics and render |
| DQ-3 Gold-to-Bronze lineage | Partial | batch ID/source metadata retained in Bronze; add lineage table |
| DQ-4 7-day cross-facility patient dedup with precision | Not implemented | Add patient-window matching and labeled evaluation |
| PRV-1 identifiers bronze only, salted hash, age bands | Implemented prototype | patient_hash and age_band in Silver |
| PRV-2 small-cell suppression and complementary suppression | Partial | helper test only; apply to every dashboard/export aggregate |
| PRV-3 role-based views | Not implemented | Add authentication and role policy |
| PRV-4 k-anonymity / differential privacy | Not implemented | Add analysis and privacy-risk evaluation |
| AN-1 EARS/CUSUM/Farrington | Partial | simple EARS-style baseline score, not full algorithms |
| AN-2 sensitivity, false alerts, detection delay, threshold curve | Not implemented | ground-truth evaluator required |
| AN-3 compare 2 methods / artefact handling | Not implemented | add CUSUM/Farrington comparison |
| AN-4 1–4 week forecasts, >=2 diseases, weather lags | Partial | seasonal-naive 1-week baseline; add 2–4 week and weather |
| AN-5 rolling-origin backtest, MAE, 80% coverage, WIS | Not implemented | add backtest evaluation |
| AN-6 resource demand conversion and uncertainty | Partial | simple illustrative allocation; define bed/IV/test-kit assumptions |
| AN-7 fixed-budget optimizer vs proportional baseline | Partial | greedy baseline only; implement MILP and comparator |
| AN-8 efficiency-equity curve >=5 budgets | Not implemented | add experiment |
| AN-9 next-year preparedness calendar by division | Partial | schematic disease-month heatmap |
| AN-10 SEIR | Not implemented | optional bonus |
| VIS-1 D3.js v7 | Implemented prototype | D3 v7 CDN in dashboard |
| VIS-2 five coordinated views | Partial | five dashboard panels, but trend/allocation are simplified |
| VIS-3 linked filtering/highlighting | Not implemented | add coordinated cross-filter interactions |
| VIS-4 aggregated Gold <=10MB | Partial | dashboard reads compact latest aggregates; measure export size |
| VIS-5 what-if sliders | Not implemented | add budget/threshold/equity controls |
| VIS-6 colorblind-safe, uncertainty, suppression, freshness | Partial | labels/freshness note; improve palette and suppression |
| VIS-7 mobile district/animated spread | Partial | responsive layout only |
| ENG-1 reproducible command and pinned deps | Implemented prototype | requirements and README |
| ENG-2 SF .25/.5/1 benchmark, <=45 min on 16GB | Not verified | run and record in experiment-log |
| ENG-3 two Spark optimizations with before/after evidence | Partial | AQE enabled; collect Spark UI evidence |
| ENG-4 tests and orchestrated retries | Partial | two small tests; add pipeline integration and DAG retries |

Do not change statuses to complete until the team has run and verified the evidence.
