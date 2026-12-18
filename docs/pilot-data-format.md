# Pilot data format

Pilot partners upload **aggregate counts only** — never patient-identifiable data.

## CSV columns
| Column | Required | Example |
|---|---|---|
| `district` | yes | `Dhaka` |
| `disease` | yes | `DENGUE` |
| `week_start` | yes | `2026-06-01` (ISO date) |
| `cases` | yes | `42` |
| `deaths` | no | `1` |

Sample: `docs/sample_aggregate.csv`

## Endpoint
`POST /api/v1/pilot/validate` with header `X-Pilot-Key: <key>` and the CSV as
multipart form field `file`. The endpoint is disabled unless `PILOT_API_KEY` is
configured on the deployment, rejects patient-identifiable columns, quarantines
invalid rows with reasons instead of failing the whole file, and returns a summary
plus simple alert backtest (cases above mean + 2 SD of the previous 4 weeks).
Uploaded data is validated in memory and not stored.
