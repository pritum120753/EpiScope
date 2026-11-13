import json

import pytest
from fastapi.testclient import TestClient

import app as api


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(api, "ANALYTICS_DIR", tmp_path)
    with TestClient(api.app) as test_client:
        yield test_client


def write_json(directory, filename, payload):
    (directory / filename).write_text(
        json.dumps(payload),
        encoding="utf-8",
    )


def test_root_describes_synthetic_prototype(client):
    response = client.get("/")

    assert response.status_code == 200
    body = response.json()
    assert body["service"] == "EpiScope API"
    assert "Synthetic" in body["data_notice"]


def test_health_endpoint_supports_get_and_head(client):
    get_response = client.get("/health")
    head_response = client.head("/health")

    assert get_response.status_code == 200
    assert get_response.json() == {
        "status": "ok",
        "service": "episcope-api",
    }
    assert head_response.status_code == 200


def test_status_reports_missing_analytics(client):
    response = client.get("/api/v1/status")

    assert response.status_code == 200
    body = response.json()
    assert body["data_type"] == "synthetic"
    assert body["all_analytics_available"] is False
    assert all(value is False for value in body["analytics"].values())


def test_status_reports_all_analytics_available(client, tmp_path):
    for filename in (
        "latest_alerts.json",
        "weekly_trend.json",
        "allocation.json",
    ):
        write_json(tmp_path, filename, [])

    response = client.get("/api/v1/status")

    assert response.status_code == 200
    assert response.json()["all_analytics_available"] is True


def test_alerts_endpoint_returns_json_array(client, tmp_path):
    expected = [{"district": "Dhaka", "disease": "DENGUE", "cases": 12}]
    write_json(tmp_path, "latest_alerts.json", expected)

    response = client.get("/api/v1/alerts")

    assert response.status_code == 200
    assert response.json() == expected


def test_missing_alert_artifact_returns_service_unavailable(client):
    response = client.get("/api/v1/alerts")

    assert response.status_code == 503
    assert "not available yet" in response.json()["detail"]


def test_weekly_trend_endpoint_returns_json_array(client, tmp_path):
    expected = [{"district": "Chattogram", "disease": "DENGUE", "cases": 8}]
    write_json(tmp_path, "weekly_trend.json", expected)

    response = client.get("/api/v1/weekly-trend")

    assert response.status_code == 200
    assert response.json() == expected


def test_allocation_endpoint_returns_json_object(client, tmp_path):
    expected = {"budget": 10000, "allocation": {"Dhaka": 100}}
    write_json(tmp_path, "allocation.json", expected)

    response = client.get("/api/v1/allocation")

    assert response.status_code == 200
    assert response.json() == expected


@pytest.mark.parametrize(
    ("filename", "endpoint", "payload"),
    [
        ("latest_alerts.json", "/api/v1/alerts", {"not": "an array"}),
        ("weekly_trend.json", "/api/v1/weekly-trend", {"not": "an array"}),
        ("allocation.json", "/api/v1/allocation", ["not", "an object"]),
    ],
)
def test_analytics_endpoints_reject_wrong_json_shape(
    client,
    tmp_path,
    filename,
    endpoint,
    payload,
):
    write_json(tmp_path, filename, payload)

    response = client.get(endpoint)

    assert response.status_code == 500
