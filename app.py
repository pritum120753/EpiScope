from pathlib import Path
import json
import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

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
    allow_methods=["GET"],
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
