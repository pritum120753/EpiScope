import pytest
from fastapi.testclient import TestClient

import app as api
from pilot.alerts import add_subscription, deliver_alerts
from pilot.store import create_org_with_admin

ALERT = {
    "district": "Dhaka", "disease": "DENGUE", "week_start": "2026-06-29",
    "cases": 80, "baseline_mean": 10.75, "threshold": 12.66,
}


@pytest.fixture
def org(tmp_path, monkeypatch):
    monkeypatch.setenv("EPISCOPE_DB_PATH", str(tmp_path / "pilot.db"))
    return create_org_with_admin("Alert Org", "admin@example.org")


def test_webhook_must_be_https(org):
    with pytest.raises(ValueError, match="https"):
        add_subscription(org["org_id"], "webhook", "http://example.org/hook", 1)


def test_delivery_sent_once_then_duplicate_skipped(org):
    add_subscription(org["org_id"], "webhook", "https://example.org/hook", 1)
    sent = []
    sender = {"webhook": lambda target, payload: sent.append((target, payload)),
              "email": lambda target, payload: None}
    first = deliver_alerts(org["org_id"], [ALERT], sender=sender)
    second = deliver_alerts(org["org_id"], [ALERT], sender=sender)
    assert first[0]["status"] == "sent"
    assert second[0]["status"] == "duplicate_skipped"
    assert len(sent) == 1


def test_delivery_failure_recorded_not_raised(org):
    add_subscription(org["org_id"], "email", "team@example.org", 1)

    def boom(target, payload):
        raise RuntimeError("SMTP down")

    results = deliver_alerts(
        org["org_id"], [ALERT],
        sender={"webhook": boom, "email": boom},
    )
    assert results[0]["status"] == "failed"


def test_subscription_endpoints_admin_only(tmp_path, monkeypatch):
    monkeypatch.setenv("EPISCOPE_DB_PATH", str(tmp_path / "pilot.db"))
    monkeypatch.setenv("PILOT_ADMIN_KEY", "bootstrap-secret")
    with TestClient(api.app) as client:
        created = client.post(
            "/api/v1/pilot/orgs",
            json={"org_name": "Sub Org", "admin_email": "a@example.org"},
            headers={"X-Admin-Key": "bootstrap-secret"},
        ).json()
        key = created["api_key"]
        response = client.post(
            "/api/v1/pilot/subscriptions",
            json={"channel": "email", "target": "team@example.org"},
            headers={"X-Api-Key": key},
        )
        assert response.status_code == 201
        listed = client.get(
            "/api/v1/pilot/subscriptions", headers={"X-Api-Key": key}
        )
        assert len(listed.json()["subscriptions"]) == 1
        assert client.get("/api/v1/pilot/subscriptions").status_code == 401
