
"""EpiScope data pipeline: Bronze, Silver, Gold and Quarantine."""

import argparse
import os
import json
import re

from pyspark.sql import SparkSession, functions as F


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--batch-id", default="batch_demo")
    parser.add_argument(
        "--master",
        default=os.environ.get("SPARK_MASTER", "local[2]"),
        help="Spark master URL (also configurable with SPARK_MASTER)",
    )
    parser.add_argument(
        "--salt",
        default=os.environ.get("EPISCOPE_HASH_SALT")
    )
    args = parser.parse_args()

    # Batch IDs become directory names; reject traversal and ambiguous paths.
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}", args.batch_id):
        parser.error("--batch-id must be 1-128 safe letters, numbers, dots, underscores, or hyphens")

    # Track processed batches to prevent duplicate processing.
    os.makedirs(args.output, exist_ok=True)

    manifest_path = os.path.join(
        args.output, "processed_batches.json"
    )

    if os.path.exists(manifest_path):
        with open(manifest_path, "r", encoding="utf-8") as f:
            processed_batches = json.load(f)
    else:
        processed_batches = []

    if args.batch_id in processed_batches:
        raise SystemExit(
            f"Batch '{args.batch_id}' already processed. Skipping."
        )

    if (
        not args.salt
        or len(args.salt) < 32
        or args.salt in {"replace-with-a-long-random-secret", "change-this-demo-salt"}
    ):
        parser.error(
            "Set EPISCOPE_HASH_SALT to a unique secret of at least 32 characters "
            "or pass --salt; the insecure demo fallback has been removed."
        )
    if not os.path.isfile(args.input):
        parser.error(f"Input file does not exist or is not a file: {args.input}")

    spark = (
    SparkSession.builder
    .appName("EpiScopePipeline")
    .master(args.master)
    .config("spark.hadoop.fs.defaultFS", "file:///")
    .config("spark.driver.memory", "1g")
    .config("spark.executor.memory", "1g")
    .config("spark.sql.shuffle.partitions", "4")
    .config("spark.sql.adaptive.enabled", "true")
    .config("spark.default.parallelism", "2")
    .getOrCreate()
)

    try:
        # Read source data
        raw = (
            spark.read
            .option("header", True)
            .option("inferSchema", True)
            .csv(args.input)
            .withColumn("ingested_at", F.current_timestamp())
            .withColumn("ingestion_batch_id", F.lit(args.batch_id))
            .withColumn("source_file", F.input_file_name())
        )

        # BRONZE: retain original source records
        bronze_path = os.path.join(
            args.output, "bronze", args.batch_id
        )
        raw.write.mode("errorifexists").parquet(bronze_path)

        # Normalize data
        df = (
            raw
            .withColumn("age", F.col("age").cast("int"))
            .withColumn("onset_date", F.to_date("onset_date"))
            .withColumn("report_date", F.to_date("report_date"))
            .withColumn("disease", F.upper(F.trim("disease")))
            .withColumn("district", F.initcap(F.trim("district")))
        )

               # Data Quality Rules (12 explicit checks)

        dq_rules = {
            "DQ01_missing_encounter_id":
                F.col("encounter_id").isNotNull(),

            "DQ02_missing_patient_id":
                F.col("patient_id").isNotNull(),

            "DQ03_missing_district":
                F.col("district").isNotNull(),

            "DQ04_missing_facility_id":
                F.col("facility_id").isNotNull(),

            "DQ05_invalid_age":
                F.col("age").between(0, 110),

            "DQ06_invalid_sex":
                F.col("sex").isin("F", "M", "U"),

            "DQ07_invalid_disease":
                F.col("disease").isin(
                    "DENGUE", "DIARRHOEA", "ILI", "MALARIA"
                ),

            "DQ08_missing_onset_date":
                F.col("onset_date").isNotNull(),

            "DQ09_missing_report_date":
                F.col("report_date").isNotNull(),

            "DQ10_report_before_onset":
                F.col("report_date") >= F.col("onset_date"),

            "DQ11_reporting_delay_over_21_days":
                F.datediff("report_date", "onset_date") <= 21,

            "DQ12_invalid_district_name":
                F.col("district").isin(
                    "Bagerhat", "Bandarban", "Barguna", "Barisal",
                    "Bhola", "Bogra", "Brahamanbaria", "Chandpur",
                    "Chittagong", "Chuadanga", "Comilla", "Cox's Bazar",
                    "Dhaka", "Dinajpur", "Faridpur", "Feni",
                    "Gaibandha", "Gazipur", "Gopalganj", "Habiganj",
                    "Jamalpur", "Jessore", "Jhalokati", "Jhenaidah",
                    "Joypurhat", "Khagrachhari", "Khulna", "Kishoreganj",
                    "Kurigram", "Kushtia", "Lakshmipur", "Lalmonirhat",
                    "Madaripur", "Magura", "Manikganj", "Maulvibazar",
                    "Meherpur", "Munshiganj", "Mymensingh", "Naogaon",
                    "Narail", "Narayanganj", "Narsingdi", "Natore",
                    "Nawabganj", "Netrakona", "Nilphamari", "Noakhali",
                    "Pabna", "Panchagarh", "Patuakhali", "Pirojpur",
                    "Rajbari", "Rajshahi", "Rangamati", "Rangpur",
                    "Satkhira", "Shariatpur", "Sherpur", "Sirajganj",
                    "Sunamganj", "Sylhet", "Tangail", "Thakurgaon"
                )
        }

        # Treat SQL NULL results as failed checks so invalid rows are
        # consistently routed to quarantine instead of disappearing.
        valid = F.lit(True)

        for rule_condition in dq_rules.values():
            valid = valid & F.coalesce(rule_condition, F.lit(False))

                # Report and save individual DQ rule results
        dq_results = []

        print("\n========== DQ Rule Results ==========")

        # Evaluate every rule count in one aggregate pass instead of
        # launching one full Spark scan per rule.
        dq_count_expressions = [
            F.sum(
                F.when(
                    ~F.coalesce(rule_condition, F.lit(False)),
                    F.lit(1),
                ).otherwise(F.lit(0))
            ).alias(rule_name)
            for rule_name, rule_condition in dq_rules.items()
        ]
        dq_counts = df.agg(*dq_count_expressions).first().asDict()

        for rule_name, rule_condition in dq_rules.items():
            failed_count = int(dq_counts.get(rule_name) or 0)
            status = "PASS" if failed_count == 0 else "FAIL"

            dq_results.append({
                "rule": rule_name,
                "failed_records": int(failed_count),
                "status": status
            })

            print(
                f"{rule_name}: {failed_count} failed records [{status}]"
            )

        quality_report = {
            "total_rules": len(dq_results),
            "rules": dq_results
        }

        report_path = os.path.join(
            args.output, "dq_quality_report.json"
        )

        with open(report_path, "w", encoding="utf-8") as report_file:
            json.dump(quality_report, report_file, indent=4)

        print(f"DQ Quality Report saved: {report_path}")

                # QUARANTINE: retain invalid records with specific reasons
        failure_reasons = [
            F.when(
                ~F.coalesce(rule_condition, F.lit(False)),
                F.lit(rule_name)
            )
            for rule_name, rule_condition in dq_rules.items()
        ]

        quarantine = (
            df.filter(~valid)
            .withColumn(
                "quarantine_reason",
                F.concat_ws(", ", *failure_reasons)
            )
        )

        quarantine_path = os.path.join(
            args.output, "quarantine"
        )
        quarantine.write.mode("append").parquet(
           quarantine_path
        )

        # SILVER: valid and deduplicated records
        clean = df.filter(valid)

        # Deterministically retain earliest report per encounter
        from pyspark.sql import Window

        dedup_window = (
            Window.partitionBy("encounter_id")
            .orderBy(
                F.col("report_date").asc(),
                F.col("source_file").asc()
            )
        )

        clean = (
            clean
            .withColumn(
                "row_number",
                F.row_number().over(dedup_window)
            )
            .filter(F.col("row_number") == 1)
            .drop("row_number")
            .withColumn(
                "patient_hash",
                F.sha2(
                    F.concat(
                        F.col("patient_id").cast("string"),
                        F.lit(args.salt)
                    ),
                    256
                )
            )
            .drop("patient_id")
            .withColumn(
                "age_band",
                F.when(F.col("age") < 5, "0-4")
                .when(F.col("age") < 15, "5-14")
                .when(F.col("age") < 50, "15-49")
                .otherwise("50+")
            )
            .drop("age")
        )

        silver_path = os.path.join(
            args.output, "silver"
        )

        if os.path.exists(silver_path):
            existing_silver = spark.read.parquet(silver_path)
            existing_ids = existing_silver.select("encounter_id").distinct()

            clean = clean.join(
                existing_ids,
                on="encounter_id",
                how="left_anti"
            )

        clean.write.mode("append").partitionBy(
            "disease"
        ).parquet(silver_path)
    

                # GOLD: rebuild weekly aggregates from all Silver records
        all_silver = spark.read.parquet(silver_path)

        gold = (
            all_silver
            .withColumn(
                "epi_week",
                F.date_trunc(
                    "week", F.col("onset_date")
                ).cast("date")
            )
            .groupBy(
                "district", "disease", "epi_week"
            )
            .agg(
                F.count("*").alias("cases"),
                F.sum(
                    F.col("admitted").cast("int")
                ).alias("admissions"),
                F.sum(
                    F.col("lab_confirmed").cast("int")
                ).alias("lab_confirmed")
            )
            .withColumn(
                "cases_per_100k",
                F.col("cases")
            )
        )

        gold_path = os.path.join(
            args.output, "gold"
        )

        gold.write.mode("overwrite").parquet(gold_path)

        # Data quality summary
        total = raw.count()
        valid_count = clean.count()
        bad_count = quarantine.count()

        print("\n========== EpiScope Pipeline Report ==========")
        print(f"Bronze records: {total}")
        print(f"Silver records: {valid_count}")
        print(f"Quarantined records: {bad_count}")
        print(
            f"Removed duplicates: "
            f"{total - valid_count - bad_count}"
        )
        print("Bronze, Silver, Gold and Quarantine created.")
        print(
            "NOTE: cases_per_100k is a placeholder. "
            "District population data is required for the "
            "actual incidence rate."
        )
        print("==============================================")

        # Save batch ID only after successful processing
        processed_batches.append(args.batch_id)

        with open(manifest_path, "w", encoding="utf-8") as f:
            json.dump(processed_batches, f, indent=4)

        print(f"Batch {args.batch_id} successfully registered.")

    finally:
        spark.stop()


if __name__ == "__main__":
    main()
