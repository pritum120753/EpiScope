import csv
import sys

import pytest

from generator import generate


EXPECTED_COLUMNS = [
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


def run_generator(monkeypatch, output_path, *extra_args):
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "generate.py",
            "--output",
            str(output_path),
            "--rows",
            "25",
            "--chunk-size",
            "7",
            "--seed",
            "4345",
            *extra_args,
        ],
    )
    generate.main()


def test_generator_writes_expected_schema_and_row_count(tmp_path, monkeypatch):
    output_path = tmp_path / "encounters.csv"

    run_generator(monkeypatch, output_path)

    with output_path.open(newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        rows = list(reader)

    assert reader.fieldnames == EXPECTED_COLUMNS
    assert len(rows) == 25
    assert all(row["batch_id"] == "seed_4345" for row in rows)
    assert all(row["encounter_id"].startswith("ENC") for row in rows)


def test_generator_output_is_deterministic_for_same_seed(tmp_path, monkeypatch):
    first_output = tmp_path / "first.csv"
    second_output = tmp_path / "second.csv"

    run_generator(monkeypatch, first_output)
    run_generator(monkeypatch, second_output)

    assert first_output.read_bytes() == second_output.read_bytes()


def test_generator_rejects_nonpositive_row_count(tmp_path, monkeypatch, capsys):
    output_path = tmp_path / "invalid.csv"
    monkeypatch.setattr(
        sys,
        "argv",
        ["generate.py", "--output", str(output_path), "--rows", "0"],
    )

    with pytest.raises(SystemExit):
        generate.main()

    assert "rows must be positive" in capsys.readouterr().err
    assert not output_path.exists()



def test_generator_rejects_nonpositive_scale(tmp_path, monkeypatch, capsys):
    output_path = tmp_path / "invalid-scale.csv"
    monkeypatch.setattr(
        sys,
        "argv",
        ["generate.py", "--output", str(output_path), "--scale", "-0.5"],
    )

    with pytest.raises(SystemExit):
        generate.main()

    assert "scale must be a finite positive number" in capsys.readouterr().err

    assert not output_path.exists()


def test_generator_rejects_nonpositive_chunk_size(tmp_path, monkeypatch, capsys):
    output_path = tmp_path / "invalid-chunk.csv"
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "generate.py",
            "--output",
            str(output_path),
            "--rows",
            "10",
            "--chunk-size",
            "0",
        ],
    )

    with pytest.raises(SystemExit):
        generate.main()

    assert "chunk-size must be positive" in capsys.readouterr().err

    assert not output_path.exists()


def test_generator_rejects_reversed_date_range(tmp_path, monkeypatch, capsys):
    output_path = tmp_path / "invalid-dates.csv"
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "generate.py",
            "--output",
            str(output_path),
            "--rows",
            "10",
            "--start",
            "2025-12-31",
            "--end",
            "2025-01-01",
        ],
    )

    with pytest.raises(SystemExit):
        generate.main()

    assert "end must be on or after" in capsys.readouterr().err

    assert not output_path.exists()
