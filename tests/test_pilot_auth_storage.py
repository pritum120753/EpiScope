import pytest
from fastapi.testclient import TestClient

import app as api
GOOD_CSV = """district,disease,week_start,cases,deaths
Dhaka,DENGUE,2026-06-01,10,0
Dhaka,DENGUE,2026-06-08,12,0
Dhaka,DENGUE,2026-06-15,11,1
Dhaka,DENGUE,2026-06-22,10,0
Dhaka,DENGUE,2026-06-29,80,2
Chattogram,DENGUE,2026-06-01,5,0
"""


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("EPISCOPE_DB_PATH", str(tmp_path / "pilot.db"))
    monkeypatch.setenv("PILOT_ADMIN_KEY", "bootstrap-secret")
    with TestClient(api.app) as test_client:
        yield test_client


def make_org(client, name="BDRCS Pilot"):
    response = client.post(
        "/api/v1/pilot/orgs",
        json={"org_name": name, "admin_email": "admin@example.org"},
        headers={"X-Admin-Key": "bootstrap-secret"},
    )
    assert response.status_code == 201
    return response.json()


def test_org_creation_requires_bootstrap_key(client):
    response = client.post(
        "/api/v1/pilot/orgs",
        json={"org_name": "X", "admin_email": "a@example.org"},
    )
    assert response.status_code == 401


def test_upload_store_and_read_back_org_scoped(client):
    org = make_org(client)
    key = org["api_key"]
    upload = client.post(
        "/api/v1/pilot/uploads",
        files={"file": ("pilot.csv", GOOD_CSV, "text/csv")},
        headers={"X-Api-Key": key},
    )
    assert upload.status_code == 201
    assert upload.json()["stored_rows"] == 6

    data = client.get("/api/v1/pilot/data", headers={"X-Api-Key": key})
    assert data.status_code == 200
    assert len(data.json()["rows"]) == 6
    assert len(data.json()["alerts"]) == 1

    other = make_org(client, name="Other Org")
    other_data = client.get(
        "/api/v1/pilot/data", headers={"X-Api-Key": other["api_key"]}
    )
    assert other_data.json()["rows"] == []


def test_viewer_cannot_upload_but_can_read(client):
    org = make_org(client)
    created = client.post(
        "/api/v1/pilot/users",
        json={"email": "viewer@example.org", "role": "viewer"},
        headers={"X-Api-Key": org["api_key"]},
    )
    assert created.status_code == 201
    viewer_key = created.json()["api_key"]

    upload = client.post(
        "/api/v1/pilot/uploads",
        files={"file": ("pilot.csv", GOOD_CSV, "text/csv")},
        headers={"X-Api-Key": viewer_key},
    )
    assert upload.status_code == 403
    assert client.get(
        "/api/v1/pilot/data", headers={"X-Api-Key": viewer_key}
    ).status_code == 200


def test_invalid_key_rejected_and_audit_recorded(client):
    org = make_org(client)
    assert client.get(
        "/api/v1/pilot/data", headers={"X-Api-Key": "epi_wrong"}
    ).status_code == 401
    audit = client.get("/api/v1/pilot/audit", headers={"X-Api-Key": org["api_key"]})
    actions = [a["action"] for a in audit.json()["audit"]]
    assert "org_created" in actions
