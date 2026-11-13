
"""EpiScope analytics: outbreak alerts, seasonal-naive
forecast baseline and illustrative resource allocation.
"""

import argparse
import json
import os
from collections import defaultdict

from pyspark.sql import SparkSession, functions as F, Window


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument("--gold", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument(
        "--master",
        default=os.environ.get("SPARK_MASTER", "local[*]"),
        help="Spark master URL (also configurable with SPARK_MASTER)",
    )
    parser.add_argument("--budget", type=int, default=10000)
    parser.add_argument("--equity-floor", type=float, default=0.05)

    args = parser.parse_args()

    os.makedirs(args.output, exist_ok=True)

    spark = (
        SparkSession.builder
        .appName("EpiScopeAnalytics")
        .master(args.master)
        .config("spark.hadoop.fs.defaultFS", "file:///")
        .config("spark.sql.shuffle.partitions", "8")
        .config("spark.sql.adaptive.enabled", "true")
        .getOrCreate()
    )

    try:
        # Read Gold data
        df = (
            spark.read
            .option("basePath", args.gold)
            .parquet(args.gold)
            .withColumn("epi_week", F.to_date("epi_week"))
        )

        # EARS-style baseline using previous four weeks
        window_alert = (
            Window
            .partitionBy("district", "disease")
            .orderBy("epi_week")
            .rowsBetween(-4, -1)
        )

        alerts = (
            df
            .withColumn(
                "baseline",
                F.avg("cases").over(window_alert)
            )
            .withColumn(
                "baseline_sd",
                F.stddev_pop("cases").over(window_alert)
            )
            .withColumn(
                "alert_score",
                (
                    F.col("cases") - F.col("baseline")
                ) / (
                    F.coalesce(
                        F.col("baseline_sd"), F.lit(0.0)
                    ) + F.lit(1.0)
                )
            )
            .withColumn(
                "alert",
                F.when(
                    F.col("baseline").isNotNull()
                    & (F.col("alert_score") >= 0.8),
                    F.lit(True)
                ).otherwise(F.lit(False))
            )
        )

        
        # CUSUM outbreak detection
        cusum_window = (
            Window
            .partitionBy("district", "disease")
            .orderBy("epi_week")
            .rowsBetween(Window.unboundedPreceding, 0)
        )

        alerts = (
            alerts
            .withColumn(
                "cusum_increment",
                F.greatest(
                    F.col("cases") - F.coalesce(
                        F.col("baseline"), F.col("cases")
                    ) - F.lit(1.0),
                    F.lit(0.0)
                )
            )
            .withColumn(
                "cusum_score",
                F.sum("cusum_increment").over(cusum_window)
            )
            .withColumn(
                "cusum_alert",
                F.col("cusum_score") >= 5.0
            )
        )

        # Farrington-style historical baseline approximation
        farrington_window = (
            Window
            .partitionBy("district", "disease")
            .orderBy("epi_week")
            .rowsBetween(-8, -1)
        )

        alerts = (
            alerts
            .withColumn(
                "farrington_mean",
                F.avg("cases").over(farrington_window)
            )
            .withColumn(
                "farrington_sd",
                F.stddev_pop("cases").over(farrington_window)
            )
            .withColumn(
                "farrington_threshold",
                F.col("farrington_mean") +
                F.lit(2.0) * F.coalesce(
                    F.col("farrington_sd"), F.lit(0.0)
                ) + F.lit(1.0)
            )
            .withColumn(
                "farrington_alert",
                F.col("farrington_mean").isNotNull() &
                (F.col("cases") > F.col("farrington_threshold"))
            )
        )

        # Save method comparison summary
        method_comparison = (
            alerts
            .groupBy("disease")
            .agg(
                F.sum(F.col("alert").cast("int")).alias("EARS_alerts"),
                F.sum(F.col("cusum_alert").cast("int")).alias("CUSUM_alerts"),
                F.sum(F.col("farrington_alert").cast("int")).alias("Farrington_alerts")
            )
        )

        method_comparison.write.mode("overwrite").json(
            os.path.join(args.output, "outbreak_method_comparison")
        )

        print("EARS, CUSUM and Farrington-style comparison exported.")


        # Save outbreak alerts
        alerts_path = os.path.join(
            args.output, "alerts_json"
        )

        alerts.orderBy(
            F.desc("epi_week")
        ).write.mode("overwrite").json(alerts_path)

                # Future 1-4 week baseline forecast
        latest_window = (
            Window
            .partitionBy("district", "disease")
            .orderBy(F.desc("epi_week"))
        )

        latest_observations = (
            df
            .withColumn(
                "row_num",
                F.row_number().over(latest_window)
            )
            .filter(F.col("row_num") == 1)
            .select(
                "district",
                "disease",
                F.col("epi_week").alias("last_observed_week"),
                F.col("cases").cast("double").alias("last_cases")
            )
        )

        forecasts = (
            latest_observations
            .withColumn(
                "forecast_horizon_weeks",
                F.explode(F.sequence(F.lit(1), F.lit(4)))
            )
            .withColumn(
                "forecast_week",
                F.date_add(
                    "last_observed_week",
                    F.col("forecast_horizon_weeks") * 7
                )
            )
            .withColumn(
                "forecast_cases",
                F.col("last_cases")
            )
            .withColumn(
                "lower_80",
                F.greatest(
                    F.lit(0.0),
                    F.col("forecast_cases") * 0.7
                )
            )
            .withColumn(
                "upper_80",
                F.col("forecast_cases") * 1.3
            )
            .withColumn(
                "model",
                F.lit("Naive Persistence Baseline")
            )
            .drop("last_cases")
        )

        
        # Synthetic seasonal weather covariates (proxy data)
        import math

        forecasts = (
            forecasts
            .withColumn("forecast_month", F.month("forecast_week"))
            .withColumn(
                "temperature_c",
                F.round(
                    26 + 4 * F.sin(
                        (F.col("forecast_month") - 4) * F.lit(math.pi / 6)
                    ),
                    2
                )
            )
            .withColumn(
                "rainfall_mm",
                F.round(
                    F.greatest(
                        F.lit(0.0),
                        150 + 120 * F.sin(
                            (F.col("forecast_month") - 7) * F.lit(math.pi / 6)
                        )
                    ),
                    2
                )
            )
            .withColumn(
                "humidity_pct",
                F.round(
                    75 + 10 * F.sin(
                        (F.col("forecast_month") - 7) * F.lit(math.pi / 6)
                    ),
                    2
                )
            )
            .drop("forecast_month")
        )

        # Rolling one-week-ahead backtesting
        backtest_window = (
            Window
            .partitionBy("district", "disease")
            .orderBy("epi_week")
        )

        backtest = (
            df
            .withColumn(
                "predicted_cases",
                F.lag("cases", 1).over(backtest_window)
            )
            .filter(F.col("predicted_cases").isNotNull())
            .withColumn(
                "absolute_error",
                F.abs(F.col("cases") - F.col("predicted_cases"))
            )
            .withColumn(
                "squared_error",
                F.pow(
                    F.col("cases") - F.col("predicted_cases"), 2
                )
            )
            .withColumn(
                "percentage_error",
                F.abs(
                    (F.col("cases") - F.col("predicted_cases")) /
                    F.greatest(F.col("cases"), F.lit(1))
                ) * 100
            )
        )

        backtest_metrics = (
            backtest
            .groupBy("disease")
            .agg(
                F.count("*").alias("test_observations"),
                F.avg("absolute_error").alias("MAE"),
                F.sqrt(F.avg("squared_error")).alias("RMSE"),
                F.avg("percentage_error").alias("MAPE")
            )
        )

        backtest_metrics.write.mode("overwrite").json(
            os.path.join(args.output, "backtest_results")
        )

        print("Rolling one-week backtesting results exported.")


        forecasts.orderBy(
            "district",
            "disease",
            "forecast_horizon_weeks"
        ).write.mode("overwrite").json(
            os.path.join(args.output, "forecasts_json")
        )

        print("Future 1-4 week forecasts exported.")

        
        # Export weekly disease trend for D3.js dashboard
        weekly_trend = (
            df
            .groupBy("epi_week", "disease")
            .agg(
                F.sum("cases").alias("cases")
            )
            .withColumn(
                "epi_week",
                F.date_format("epi_week", "yyyy-MM-dd")
            )
            .orderBy("epi_week", "disease")
        )

        trend_rows = [
            json.loads(row)
            for row in weekly_trend.toJSON().collect()
        ]

        with open(
            os.path.join(args.output, "weekly_trend.json"),
            "w",
            encoding="utf-8"
        ) as file:
            json.dump(trend_rows, file, indent=2)

        print("Weekly disease trend exported.")


        # Latest alert for each district and disease
        latest_window = (
            Window
            .partitionBy("district", "disease")
            .orderBy(F.desc("epi_week"))
        )

        latest = (
            alerts
            .withColumn(
                "rn",
                F.row_number().over(latest_window)
            )
            .filter(F.col("rn") == 1)
            .drop("rn")
        )

        # Export only aggregated data
        rows = (
            latest
            .select(
                "district",
                "disease",
                "cases",
                "alert_score",
                "alert"
            )
            .toJSON()
            .collect()
        )

        latest_data = [
            json.loads(row) for row in rows
        ]

        with open(
            os.path.join(
                args.output, "latest_alerts.json"
            ),
            "w",
            encoding="utf-8"
        ) as file:
            json.dump(
                latest_data,
                file,
                indent=2
            )

    finally:
        spark.stop()

    
    # Illustrative district-wise resource allocation
    by_district = defaultdict(int)

    for row in latest_data:
        district = row["district"]
        cases = int(row["cases"] or 0)
        by_district[district] += max(cases, 0)

    if by_district:
        districts = sorted(by_district.keys())
        n = len(districts)

        if args.budget < 0:
            raise ValueError("Budget cannot be negative.")

        if not 0 <= args.equity_floor <= 1:
            raise ValueError("Equity floor must be between 0 and 1.")

        total_cases = sum(by_district.values())

        # Use equal weights if no positive cases are available
        if total_cases == 0:
            weights = {d: 1 for d in districts}
            total_cases = n
        else:
            weights = by_district

        # Reserve the equity portion and distribute it equally
        equity_pool = int(args.budget * args.equity_floor)
        base = equity_pool // n
        extra = equity_pool % n

        allocation = {
            district: base + (1 if i < extra else 0)
            for i, district in enumerate(districts)
        }

        # Distribute the remaining budget proportionally
        remaining_budget = args.budget - equity_pool

        raw_shares = {
            district: remaining_budget * weights[district] / total_cases
            for district in districts
        }

        for district in districts:
            allocation[district] += int(raw_shares[district])

        # Distribute rounding remainder using largest remainder method
        remainder = args.budget - sum(allocation.values())

        ranked = sorted(
            districts,
            key=lambda d: (
                raw_shares[d] - int(raw_shares[d]),
                d
            ),
            reverse=True
        )

        for district in ranked[:remainder]:
            allocation[district] += 1

    else:
        allocation = {}


    allocation_result = {
        "budget": args.budget,
        "equity_floor_fraction": args.equity_floor,
        "allocation": allocation
    }

    with open(
        os.path.join(args.output, "allocation.json"),
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            allocation_result,
            file,
            indent=2
        )

    print("\n========== EpiScope Analytics Report ==========")
    print("Outbreak alerts saved.")
    print("Forecast baseline saved.")
    print("Latest district alerts exported.")
    print("Illustrative resource allocation saved.")
    print("Output directory:", args.output)
    print("===============================================")


if __name__ == "__main__":
    main()

