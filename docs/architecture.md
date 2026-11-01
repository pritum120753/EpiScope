# Architecture and design rationale

## Logical flow
Synthetic/approved sources -> immutable Bronze -> validated and pseudonymized Silver -> district/disease/week Gold -> analytics outputs -> D3 browser dashboard.

## Layers
- **Bronze:** raw source fields plus ingestion timestamp, source file and batch ID. Append-only by batch.
- **Silver:** normalized dates/categories, validation, de-duplication, patient pseudonymization, age bands. Patient direct identifier removed.
- **Gold:** aggregated counts by district, disease and epidemiological week. No patient-level data.

## Design trade-offs
1. Sensitivity vs specificity: use a transparent baseline z-score alert; evaluate threshold against injected ground truth before operational use.
2. Granularity vs privacy: district-level aggregates; suppress cells 1–4 and avoid line-level dashboard exports.
3. Efficiency vs equity: allocation baseline uses case burden and a minimum allocation floor; evaluate against population-proportional baseline.
4. Freshness vs cost: batch pipeline is implemented first; streaming is a future extension.
5. Accuracy vs interpretability: seasonal-naive forecast is an explainable benchmark; richer models require backtesting and uncertainty calibration.

## Important implementation gaps
This starter does not yet integrate live administrative boundaries, WorldPop/BBS population, Open-Meteo weather, DHIS2, facility registry or inventory feeds. Add them with source licences, checksums, provenance, schema contracts and district crosswalks. The current `cases_per_100k` field is deliberately marked as a placeholder until population denominators are joined.
