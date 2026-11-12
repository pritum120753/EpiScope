# Synthetic demo data notice

The JSON files in this directory are precomputed, synthetic demonstration artifacts used by the hosted EpiScope API so that the live dashboard can display example analytics.

The weekly trend artifact was selected from the report-aligned synthetic analytics output for consistency with the project report. These files are static published artifacts: the hosted API reads and serves them; it does not generate new data or run the full PySpark pipeline for each request.

They are not observed, official, or live public-health records from Bangladesh. They must not be used for clinical decisions, public-health operations, outbreak response, or real resource allocation.

To refresh the hosted demo, run and validate the local generator, PySpark pipeline and analytics jobs, review the resulting outputs, then publish the intended synthetic analytics artifacts through the repository deployment workflow. Document the source, generation parameters and commit for each refresh.
