import pytest
from fastapi.testclient import TestClient

import app as api
from pilot.ingest import PilotDataError, backtest_alerts, parse_and_validate

GOOD_CSV = """district,disease,week_start,cases,deaths
Dhaka,DENGUE,2026-06-01,10,0
Dhaka,DENGUE,2026-06-08,12,0
Dhaka,DENGUE,2026-06-15,11,1
Dhaka,DENGUE,2026-06-22,10,0
Dhaka,DENGUE,2026-06-29,80,2
Chattogram,DENGUE,2026-06-01,5,0
"""


def test_parse_accepts_good_rows():
    result = parse_and_validate(GOOD_CSV)
    assert len(result["accepted"]) == 6
    assert result["quarantined"] == []


def test_parse_quarantines_bad_rows_with_reasons():
    csv_text = GOOD_CSV + "Dhaka,DENGUE,not-a-date,-3,0\n,DENGUE,2026-07-06,5,9\n"
    result = parse_and_validate(csv_text)
    assert len(result["accepted"]) == 6
    assert len(result["quarantined"]) == 2
    reasons = " ".join(r for q in result["quarantined"] for r in q["reasons"])
    assert "week_start" in reasons
    assert "deaths cannot exceed cases" in reasons


def test_parse_rejects_patient_identifiable_columns():
    with pytest.raises(PilotDataError, match="Patient-identifiable"):
        parse_and_validate(
            "district,disease,week_start,cases,patient_name\nDhaka,DENGUE,2026-06-01,1,X\n"
        )


def test_parse_rejects_missing_columns():
    with pytest.raises(PilotDataError, match="Missing required columns"):
        parse_and_validate("district,cases\nDhaka,1\n")


def test_backtest_flags_spike_week():
    result = parse_and_validate(GOOD_CSV)
    alerts = backtest_alerts(result["accepted"])
    assert len(alerts) == 1
    assert alerts[0]["district"] == "Dhaka"
    assert alerts[0]["week_start"] == "2026-06-29"
    assert alerts[0]["cases"] == 80


@pytest.fixture
def client():
    with TestClient(api.app) as test_client:
        yield test_client


def upload(client, headers=None):
    return client.post(
        "/api/v1/pilot/validate",
        files={"file": ("pilot.csv", GOOD_CSV, "text/csv")},
        headers=headers or {},
    )


def test_pilot_endpoint_disabled_without_key_configured(client, monkeypatch):
    monkeypatch.delenv("PILOT_API_KEY", raising=False)
    assert upload(client).status_code == 503


def test_pilot_endpoint_rejects_wrong_key(client, monkeypatch):
    monkeypatch.setenv("PILOT_API_KEY", "test-key")
    assert upload(client, {"X-Pilot-Key": "wrong"}).status_code == 401


def test_pilot_endpoint_validates_and_backtests(client, monkeypatch):
    monkeypatch.setenv("PILOT_API_KEY", "test-key")
    response = upload(client, {"X-Pilot-Key": "test-key"})
    assert response.status_code == 200
    body = response.json()
    assert body["summary"]["accepted_rows"] == 6
    assert body["summary"]["total_cases"] == 128
    assert len(body["summary"]["alerts"]) == 1


def test_pilot_report_returns_pdf(client, monkeypatch):
    monkeypatch.setenv("PILOT_API_KEY", "test-key")
    response = client.post(
        "/api/v1/pilot/report",
        files={"file": ("pilot.csv", GOOD_CSV, "text/csv")},
        headers={"X-Pilot-Key": "test-key"},
    )
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert response.content.startswith(b"%PDF")
    assert len(response.content) > 1000


def test_pilot_report_requires_key(client, monkeypatch):
    monkeypatch.setenv("PILOT_API_KEY", "test-key")
    response = client.post(
        "/api/v1/pilot/report",
        files={"file": ("pilot.csv", GOOD_CSV, "text/csv")},
    )
    assert response.status_code == 401
