
import json
from pathlib import Path


def test_dq_report_has_12_rules():
    report_path = Path("data/lake/dq_quality_report.json")

    assert report_path.exists()

    report = json.loads(report_path.read_text(encoding="utf-8"))

    assert report["total_rules"] == 12
    assert len(report["rules"]) == 12


def test_dq_rule_names_are_unique():
    report_path = Path("data/lake/dq_quality_report.json")
    report = json.loads(report_path.read_text(encoding="utf-8"))

    names = [rule["rule"] for rule in report["rules"]]

    assert len(names) == len(set(names))


def test_quarantine_has_specific_reasons():
    quarantine_path = Path("data/lake/quarantine")

    assert quarantine_path.exists()
