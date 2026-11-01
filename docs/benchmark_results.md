# EpiScope Performance Benchmark Results

## 1. Test Environment
- Operating System: Windows
- Python Version: 3.11.9
- Apache Spark Version: 3.5.3
- Java Version: JDK 17
- Execution Mode: Local Spark (`local[2]`)
- Random Seed: 4345

## 2. Synthetic Data Generation Benchmark

| Records | Generation Time | CSV File Size |
|---:|---:|---:|
| 100,000 | 3.91 seconds | 11.93 MB |
| 1,000,000 | 37.01 seconds | 119.36 MB |
| 5,000,000 | 187.66 seconds | 0.58 GB |
| 25,000,000 | 912.13 seconds | 2.91 GB |

- District Coverage: 64 Bangladesh districts
- Data Period: 2021–2025
- Generation Method: Deterministic chunk-based generation

## 3. Full-Scale Spark Pipeline Benchmark

| Metric | Result |
|---|---:|
| Input Records | 25,000,000 |
| Bronze Records | 25,000,000 |
| Silver Records | 22,909,624 |
| Quarantined Records | 1,663,512 |
| Duplicate Records Removed | 426,864 |
| DQ Rules | 12 |
| Pipeline Execution Time | 508.53 seconds |
| Execution Time in Minutes | 8.48 minutes |

All input records are accounted for:

22,909,624 + 1,663,512 + 426,864 = 25,000,000.

## 4. Data Quality and Testing

- 12 explicit Data Quality rules implemented.
- Invalid age records detected by DQ05.
- Invalid records retained in quarantine with specific failure reasons.
- Patient identifiers hashed in the Silver layer.
- Five automated tests passed.
- Incremental batch ID tracking tested.
- Repeated processing of the same batch correctly skipped.

## 5. Incremental Processing Test

A separate test batch containing 1,000 records was processed successfully.

| Metric | Result |
|---|---:|
| Test Batch Records | 1,000 |
| Bronze Records | 1,000 |
| Silver Records | 925 |
| Quarantined Records | 57 |
| Duplicates Removed | 18 |
| Repeated Batch Processing | Skipped |

The repeated batch test confirmed that an already registered batch ID is not processed again.

## 6. Performance Observations

The generator successfully produced 25 million synthetic encounter records covering all 64 Bangladesh districts.

The Spark pipeline processed the full dataset in approximately 8.48 minutes on the local Windows environment.

The incremental batch test demonstrated batch registration and duplicate batch prevention.

## 7. Benchmark Limitations

These results were measured on a local Windows environment using a two-worker local Spark configuration. They should not be interpreted as distributed-cluster performance.

The current implementation still requires additional work on late-arrival watermark processing, crash recovery, weather-based forecasting, rolling backtesting, advanced outbreak-method comparison, and optimization-based resource allocation.

The measured results represent actual local execution, not projected cluster performance.