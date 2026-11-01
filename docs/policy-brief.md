# Policy Brief (two-page target): Using EpiScope to support district preparedness

## Decision context
Bangladesh faces seasonal and geographically uneven disease burdens. A national surveillance view can help decision-makers identify districts that may need closer review, anticipate service pressure and compare alternative resource-allocation plans. EpiScope is an academic prototype intended to demonstrate this workflow using synthetic data.

## What the prototype can support
1. A common weekly district/disease summary.
2. Transparent statistical flags that help analysts prioritize investigation.
3. A simple forecast baseline for planning discussions.
4. A resource-allocation scenario that makes budget and equity assumptions visible.
5. A dashboard that communicates patterns without exposing patient-level records.

## What it cannot support yet
The prototype is not validated for operational decisions. It does not currently ingest verified live DHIS2 feeds, official population denominators, weather observations or facility inventory. Its baseline alert and forecast methods require rigorous backtesting. Its allocation logic is illustrative and must be replaced or validated against operational constraints.

## Recommended safeguards before piloting
- Establish data-sharing agreements, lawful purpose, access controls and retention limits.
- Use official district population denominators and document boundary crosswalks.
- Monitor reporting completeness and delays; distinguish a reporting artefact from a true decline.
- Evaluate sensitivity, false alerts and detection delay across diseases and districts.
- Publish uncertainty and suppression rules; never expose line-level records.
- Keep final decisions with qualified public-health officials and record overrides.
- Audit equity by remoteness, population, facility capacity and vulnerable groups.

## Recommended next steps
Run a controlled retrospective evaluation with authorized, de-identified data; invite district epidemiologists and hospital managers to review alert usefulness; validate resource conversion assumptions; and conduct a privacy impact assessment before any real deployment.
