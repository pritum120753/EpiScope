# EpiScope: A Big Data Surveillance, Forecasting and Response-Planning Platform for Bangladesh

**CSE 4345 — Big Data Analytics, Spring 2026**  
**Group members:** Pritum Kumar Shill (0222220005101106); Rajesh Das Joy (0222220005101103); Sajid Bin Kamal (0222220005101114)

## Abstract
EpiScope is proposed as a district-level disease surveillance and response-planning platform for Bangladesh. It is designed to organize synthetic or appropriately licensed surveillance data into a Bronze/Silver/Gold lake, detect unusual disease activity, produce short-horizon forecasts and support transparent allocation of constrained response resources. The prototype demonstrates a configurable synthetic encounter generator, a PySpark batch pipeline, an explainable alert baseline, a seasonal-naive forecast baseline and a D3.js dashboard. All results must be populated from actual executions before submission. This is an academic prototype and is not suitable for clinical or operational decisions.

## 1. Problem and stakeholders
The system addresses delayed/incomplete reporting, geographic variation, seasonal disease patterns and limited response resources. Stakeholders include national health policymakers, surveillance epidemiologists, district health officers, hospital managers, vector-control teams, the public and privacy regulators. Their needs conflict: rapid alerts can increase false alarms; detailed geography can increase privacy risk; efficiency can conflict with equitable allocation; freshness can increase infrastructure cost; and complex models can reduce interpretability.

## 2. Complex engineering problem analysis
Discuss P1–P7 using the assignment's definitions. In particular, explain the depth of specialist knowledge needed for distributed processing, epidemiological surveillance, forecasting, optimization and privacy; the conflicting requirements C1–C5; and how the data pipeline, analytics, privacy and dashboard depend on one another. Insert evidence from implementation and tests rather than generic claims.

## 3. Architecture
Describe ingestion, immutable Bronze, validated/pseudonymized Silver, aggregated Gold, analytics and D3 serving. Compare local files, HDFS and S3-compatible storage; justify the chosen prototype and document the limitations. Include a data-flow diagram and schemas.

## 4. Data generation, quality and privacy
Describe deterministic seeds, district coverage, disease codes, reporting delay, injected defects and outbreak ground truth. List at least 12 independently testable data-quality rules. Explain salted pseudonymization, age bands, small-cell suppression, complementary suppression, role-based access and residual re-identification risks.

## 5. Analytics
Describe the selected detection method(s), threshold, baseline, evaluation metrics and comparison with ground truth. Report sensitivity, false alerts per district-year and median detection delay only after running the evaluator. Describe 1–4 week forecasts and rolling-origin backtesting using MAE, 80% prediction-interval coverage and WIS. Explain conversion from cases to beds, IV fluids and test kits with explicit assumptions. Formulate the allocation objective, budget constraint, equity floor and transport capacity; compare with population-proportional allocation.

## 6. Dashboard and usability
Explain the five required views, coordinated interactions, tooltips, uncertainty, suppression, timestamps, accessibility and browser payload size. Include screenshots and feedback from at least two non-CS users if collected.

## 7. Results and performance
Insert actual runtime, memory, scale, row counts, quality metrics and Spark optimization comparisons. Include SF .25, .5 and 1.0. Do not report unmeasured results.

## 8. Ethics, societal and sustainability
Discuss synthetic data, consent, privacy, bias from uneven facility reporting, district equity, false reassurance/alert fatigue, model drift, explainability, low-resource deployment and responsible human oversight.

## 9. Limitations and future work
Current starter limitations include synthetic-only feeds, no real population denominator/weather integration, batch rather than streaming ingestion, incomplete evaluation, simple forecast and greedy allocation. Prioritize validated population/weather joins, Delta/Iceberg incremental merge, two detector comparison, rolling backtest, MILP optimization and authenticated role views.

## References
Add the exact sources actually used (assignment brief, official dataset documentation, Spark/D3 documentation, methods papers). Use a consistent IEEE citation style and verify every citation.
