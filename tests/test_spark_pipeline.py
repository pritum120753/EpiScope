import csv
import hashlib
import json
import sys
from pathlib import Path

import pytest
from pyspark.sql import SparkSession

from pipeline import run_pipeline


CSV_COLUMNS = [
    "encounter_id",
    "patient_id",
    "district",
    "facility_id",
    "disease",
    "icd10",
    "onset_date",
    "report_date",
    "age",
    "sex",
    "lab_confirmed",
    "admitted",
    "outcome",
    "batch_id",
]


def write_test_input(path: Path) -> None:
    valid_record = {
        "encounter_id": "ENC000000000001",
        "patient_id": "patient-001",
        "district": "Dhaka",
        "facility_id": "FAC0001",
        "disease": "DENGUE",
        "icd10": "A90",
        "onset_date": "2025-01-01",
        "report_date": "2025-01-03",
        "age": "35",
        "sex": "F",
        "lab_confirmed": "true",
        "admitted": "false",
        "outcome": "RECOVERED",
        "batch_id": "integration-test",
    }
    duplicate_record = {
        **valid_record,
        "patient_id": "patient-duplicate",
        "report_date": "2025-01-04",
    }
    invalid_record = {
        **valid_record,
        "encounter_id": "ENC000000000002",
        "patient_id": "patient-invalid",
        "age": "130",
    }
    missing_facility_record = {
        **valid_record,
        "encounter_id": "ENC000000000003",
        "patient_id": "patient-missing-facility",
        "facility_id": "",
    }

    with path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        writer.writerows([
            valid_record,
            duplicate_record,
            invalid_record,
            missing_facility_record,
        ])


def run_pipeline_batch(
    monkeypatch,
    input_path: Path,
    output_path: Path,
    batch_id: str,
    salt: str,
) -> None:
    monkeypatch.setenv("SPARK_LOCAL_IP", "127.0.0.1")
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "run_pipeline.py",
            "--input",
            str(input_path),
            "--output",
            str(output_path),
            "--batch-id",
            batch_id,
            "--salt",
            salt,
        ],
    )
    run_pipeline.main()


def test_pipeline_creates_and_validates_all_lakehouse_layers(
    tmp_path,
    monkeypatch,
):
    input_path = tmp_path / "encounters.csv"
    output_path = tmp_path / "lake"
    batch_id = "ci-integration-001"
    salt = "ci-integration-test-salt-with-32chars"
    write_test_input(input_path)

    run_pipeline_batch(
        monkeypatch,
        input_path,
        output_path,
        batch_id,
        salt,
    )

    bronze_path = output_path / "bronze" / batch_id
    silver_path = output_path / "silver"
    gold_path = output_path / "gold"
    quarantine_path = output_path / "quarantine"

    assert bronze_path.is_dir()
    assert silver_path.is_dir()
    assert gold_path.is_dir()
    assert quarantine_path.is_dir()

    manifest = json.loads(
        (output_path / "processed_batches.json").read_text(encoding="utf-8")
    )
    assert manifest == [batch_id]

    quality_report = json.loads(
        (output_path / "dq_quality_report.json").read_text(encoding="utf-8")
    )
    assert quality_report["total_rules"] == 12
    failed_rules = {
        rule["rule"]: rule["failed_records"]
        for rule in quality_report["rules"]
    }
    assert failed_rules["DQ04_missing_facility_id"] == 1
    assert failed_rules["DQ05_invalid_age"] == 1
    assert all(
        failed_rules[rule] == 0
        for rule in failed_rules
        if rule not in {"DQ04_missing_facility_id", "DQ05_invalid_age"}
    )

    spark = (
        SparkSession.builder
        .appName("EpiScopePipelineIntegrationAssertions")
        .master("local[2]")
        .config("spark.ui.enabled", "false")
        .getOrCreate()
    )
    try:
        bronze = spark.read.parquet(str(bronze_path))
        silver = spark.read.parquet(str(silver_path))
        gold = spark.read.parquet(str(gold_path))
        quarantine = spark.read.parquet(str(quarantine_path))

        assert bronze.count() == 4
        assert silver.count() == 1
        assert gold.count() == 1
        assert quarantine.count() == 2

        silver_row = silver.first()
        expected_hash = hashlib.sha256(
            ("patient-001" + salt).encode()
        ).hexdigest()
        assert silver_row["patient_hash"] == expected_hash
        assert "patient_id" not in silver.columns
        assert "age" not in silver.columns
        assert silver_row["age_band"] == "15-49"

        quarantine_rows = {
            row["encounter_id"]: row
            for row in quarantine.collect()
        }
        assert set(quarantine_rows) == {
            "ENC000000000002",
            "ENC000000000003",
        }
        assert "DQ05_invalid_age" in quarantine_rows[
            "ENC000000000002"
        ]["quarantine_reason"]
        assert "DQ04_missing_facility_id" in quarantine_rows[
            "ENC000000000003"
        ]["quarantine_reason"]
    finally:
        spark.stop()


def test_pipeline_refuses_to_process_the_same_batch_twice(
    tmp_path,
    monkeypatch,
    capsys,
):
    output_path = tmp_path / "lake"
    output_path.mkdir()
    manifest = output_path / "processed_batches.json"
    manifest.write_text(
        json.dumps(["already-processed"]),
        encoding="utf-8",
    )

    monkeypatch.setattr(
        sys,
        "argv",
        [
            "run_pipeline.py",
            "--input",
            str(tmp_path / "unused.csv"),
            "--output",
            str(output_path),
            "--batch-id",
            "already-processed",
        ],
    )

    with pytest.raises(SystemExit, match="already processed"):
        run_pipeline.main()



def test_pipeline_requires_a_strong_hash_salt(tmp_path, monkeypatch, capsys):
    monkeypatch.delenv("EPISCOPE_HASH_SALT", raising=False)
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "run_pipeline.py",
            "--input",
            str(tmp_path / "unused.csv"),
            "--output",
            str(tmp_path / "lake"),
            "--batch-id",
            "salt-check",
        ],
    )

    with pytest.raises(SystemExit):
        run_pipeline.main()

    assert "EPISCOPE_HASH_SALT" in capsys.readouterr().err


def test_pipeline_rejects_unsafe_batch_id_before_creating_output(
    tmp_path,
    monkeypatch,
    capsys,
):
    output_path = tmp_path / "lake"
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "run_pipeline.py",
            "--input",
            str(tmp_path / "unused.csv"),
            "--output",
            str(output_path),
            "--batch-id",
            "../outside",
        ],
    )

    with pytest.raises(SystemExit):
        run_pipeline.main()

    assert "safe letters" in capsys.readouterr().err

    assert not output_path.exists()



def test_pipeline_rejects_example_placeholder_salt(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv(
        "EPISCOPE_HASH_SALT",
        "replace-with-a-long-random-secret",
    )
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "run_pipeline.py",
            "--input",
            str(tmp_path / "unused.csv"),
            "--output",
            str(tmp_path / "lake"),
            "--batch-id",
            "placeholder-check",
        ],
    )

    with pytest.raises(SystemExit):
        run_pipeline.main()

    assert "EPISCOPE_HASH_SALT" in capsys.readouterr().err
