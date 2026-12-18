from pathlib import Path
import json
import os

from fastapi import FastAPI, File, Header, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response

ROOT = Path(__file__).resolve().parent
ANALYTICS_DIR = ROOT / "data" / "analytics"

app = FastAPI(
    title="EpiScope API",
    description="API for the EpiScope synthetic Bangladesh disease-surveillance prototype.",
    version="0.1.0",
)

# The dashboard is a public demo. Restrict this list to the deployed dashboard
# origin before using any non-synthetic or sensitive data.
allowed_origins = os.getenv("CORS_ORIGINS", "*").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in allowed_origins if origin.strip()],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

def load_analytics(filename: str):
    path = ANALYTICS_DIR / filename
    if not path.exists():
        raise HTTPException(
            status_code=503,
            detail=f"{filename} is not available yet. Run the synthetic-data pipeline and publish its analytics output.",
        )
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise HTTPException(status_code=500, detail=f"Could not read {filename}.") from exc

@app.get("/")
def root():
    return {
        "service": "EpiScope API",
        "status": "online",
        "docs": "/docs",
        "health": "/health",
        "data_notice": "Synthetic academic prototype only; not for clinical or operational decisions.",
    }

@app.get("/health")
@app.head("/health")
def health():
    return {"status": "ok", "service": "episcope-api"}

@app.get("/api/v1/status")
def status():
    expected = ["latest_alerts.json", "weekly_trend.json", "allocation.json"]
    available = {name: (ANALYTICS_DIR / name).exists() for name in expected}
    return {
        "api": "online",
        "analytics": available,
        "all_analytics_available": all(available.values()),
        "data_type": "synthetic",
    }

@app.get("/api/v1/alerts")
def alerts():
    data = load_analytics("latest_alerts.json")
    if not isinstance(data, list):
        raise HTTPException(status_code=500, detail="latest_alerts.json must contain a JSON array.")
    return JSONResponse(content=data)

@app.get("/api/v1/weekly-trend")
def weekly_trend():
    data = load_analytics("weekly_trend.json")
    if not isinstance(data, list):
        raise HTTPException(status_code=500, detail="weekly_trend.json must contain a JSON array.")
    return JSONResponse(content=data)

@app.get("/api/v1/allocation")
def allocation():
    data = load_analytics("allocation.json")
    if not isinstance(data, dict):
        raise HTTPException(status_code=500, detail="allocation.json must contain a JSON object.")
    return JSONResponse(content=data)


# --- Pilot ingest (partner aggregate data) ---
# Fail-closed: the endpoint stays disabled until PILOT_API_KEY is configured,
# so the public synthetic demo can never accept uploads by accident.
MAX_UPLOAD_BYTES = 5 * 1024 * 1024


async def _read_pilot_csv(file: UploadFile, x_pilot_key: str | None) -> dict:
    expected_key = os.getenv("PILOT_API_KEY")
    if not expected_key:
        raise HTTPException(
            status_code=503,
            detail="Pilot ingest is not enabled on this deployment.",
        )
    if x_pilot_key != expected_key:
        raise HTTPException(status_code=401, detail="Invalid pilot API key.")
    raw = await file.read()
    if len(raw) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="Upload exceeds 5 MB limit.")
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise HTTPException(status_code=422, detail="CSV must be UTF-8 encoded.") from exc

    from pilot.ingest import PilotDataError, parse_and_validate

    try:
        return parse_and_validate(text)
    except PilotDataError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.post("/api/v1/pilot/validate")
async def pilot_validate(
    file: UploadFile = File(...),
    x_pilot_key: str | None = Header(default=None),
):
    from pilot.ingest import summarise

    result = await _read_pilot_csv(file, x_pilot_key)
    return {
        "summary": summarise(result),
        "quarantined": result["quarantined"][:100],
        "data_notice": "Pilot validation only; uploaded data is not stored.",
    }


@app.post("/api/v1/pilot/report")
async def pilot_report(
    file: UploadFile = File(...),
    x_pilot_key: str | None = Header(default=None),
):
    from pilot.report import build_weekly_report_pdf

    result = await _read_pilot_csv(file, x_pilot_key)
    if not result["accepted"]:
        raise HTTPException(
            status_code=422, detail="No valid rows to report on."
        )
    pdf_bytes = build_weekly_report_pdf(result)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": 'attachment; filename="episcope-weekly-report.pdf"'
        },
    )


# --- Pilot organisations, users and stored data ---
# Bootstrap is fail-closed behind PILOT_ADMIN_KEY; afterwards each user has
# their own API key (shown once, stored hashed) scoped to one organisation.


def _require_user(x_api_key: str | None, roles: set[str] | None = None) -> dict:
    from pilot.store import authenticate

    user = authenticate(x_api_key)
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid API key.")
    if roles and user["role"] not in roles:
        raise HTTPException(status_code=403, detail="Role cannot do this.")
    return user


@app.post("/api/v1/pilot/orgs", status_code=201)
async def pilot_create_org(
    payload: dict,
    x_admin_key: str | None = Header(default=None),
):
    expected = os.getenv("PILOT_ADMIN_KEY")
    if not expected:
        raise HTTPException(
            status_code=503, detail="Pilot onboarding is not enabled."
        )
    if x_admin_key != expected:
        raise HTTPException(status_code=401, detail="Invalid admin key.")
    org_name = str(payload.get("org_name", "")).strip()
    admin_email = str(payload.get("admin_email", "")).strip()
    if not org_name or "@" not in admin_email:
        raise HTTPException(
            status_code=422, detail="org_name and a valid admin_email are required."
        )
    from pilot.store import create_org_with_admin

    try:
        created = create_org_with_admin(org_name, admin_email)
    except Exception as exc:
        raise HTTPException(
            status_code=409, detail="Organisation already exists."
        ) from exc
    created["notice"] = "Store the api_key now; it is shown only once."
    return created


@app.post("/api/v1/pilot/users", status_code=201)
async def pilot_create_user(
    payload: dict,
    x_api_key: str | None = Header(default=None),
):
    user = _require_user(x_api_key, roles={"admin"})
    email = str(payload.get("email", "")).strip()
    role = str(payload.get("role", "viewer")).strip()
    if "@" not in email:
        raise HTTPException(status_code=422, detail="A valid email is required.")
    from pilot.store import create_user

    try:
        created = create_user(user["org_id"], email, role, user["user_id"])
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=409, detail="User already exists in this organisation."
        ) from exc
    created["notice"] = "Store the api_key now; it is shown only once."
    return created


@app.post("/api/v1/pilot/uploads", status_code=201)
async def pilot_upload(
    file: UploadFile = File(...),
    x_api_key: str | None = Header(default=None),
):
    user = _require_user(x_api_key, roles={"admin", "uploader"})
    raw = await file.read()
    if len(raw) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="Upload exceeds 5 MB limit.")
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise HTTPException(status_code=422, detail="CSV must be UTF-8 encoded.") from exc
    from pilot.ingest import PilotDataError, parse_and_validate, summarise
    from pilot.store import store_upload

    try:
        result = parse_and_validate(text)
    except PilotDataError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    stored = store_upload(
        user["org_id"], user["user_id"], file.filename or "upload.csv", result
    )
    from pilot.alerts import deliver_alerts
    from pilot.ingest import backtest_alerts
    from pilot.store import list_case_rows

    deliveries = deliver_alerts(
        user["org_id"], backtest_alerts(list_case_rows(user["org_id"]))
    )
    return {**stored, "summary": summarise(result),
            "quarantined": result["quarantined"][:100],
            "alert_deliveries": deliveries}


@app.get("/api/v1/pilot/data")
async def pilot_data(x_api_key: str | None = Header(default=None)):
    user = _require_user(x_api_key)
    from pilot.ingest import backtest_alerts
    from pilot.store import list_case_rows

    rows = list_case_rows(user["org_id"])
    return {"org_name": user["org_name"], "rows": rows,
            "alerts": backtest_alerts(rows)}


@app.get("/api/v1/pilot/audit")
async def pilot_audit(x_api_key: str | None = Header(default=None)):
    user = _require_user(x_api_key, roles={"admin"})
    from pilot.store import list_audit

    return {"org_name": user["org_name"], "audit": list_audit(user["org_id"])}



@app.post("/api/v1/pilot/subscriptions", status_code=201)
async def pilot_add_subscription(
    payload: dict,
    x_api_key: str | None = Header(default=None),
):
    user = _require_user(x_api_key, roles={"admin"})
    from pilot.alerts import add_subscription

    try:
        return add_subscription(
            user["org_id"],
            str(payload.get("channel", "")).strip(),
            str(payload.get("target", "")).strip(),
            user["user_id"],
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.get("/api/v1/pilot/subscriptions")
async def pilot_list_subscriptions(
    x_api_key: str | None = Header(default=None),
):
    user = _require_user(x_api_key, roles={"admin"})
    from pilot.alerts import list_subscriptions

    return {"subscriptions": list_subscriptions(user["org_id"])}
