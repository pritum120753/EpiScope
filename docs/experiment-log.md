# Experiment log

Fill this file with actual measured results. Never fabricate benchmark values.

| Date | Commit | Scale factor / rows | Hardware (CPU/RAM) | Spark version | Runtime | Output size | Notes |
|---|---|---:|---|---|---:|---:|---|
| Not run | - | - | - | - | - | - | Run SF .25, .50 and 1.00 |

## Evaluation plan
- Measure generation time separately from Spark pipeline time.
- Record input rows, valid rows, quarantined rows and duplicate count.
- Compare baseline Spark configuration against AQE/partition pruning or broadcast join.
- Use Spark UI screenshots to support optimization claims.
