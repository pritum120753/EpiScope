"""Validate aggregate surveillance CSV uploads and backtest simple alerts.

Expected columns: district, disease, week_start, cases
Optional columns: deaths

Data must be aggregate counts only. Rows that look patient-identifiable
(extra identity columns) are rejected at the header level.
"""

from __future__ import annotations

import csv
import io
import statistics
from collections import defaultdict
from datetime import date

REQUIRED_COLUMNS = {"district", "disease", "week_start", "cases"}
OPTIONAL_COLUMNS = {"deaths"}
FORBIDDEN_COLUMNS = {
    "name", "patient_name", "phone", "mobile", "nid", "national_id",
    "address", "email",
}
MAX_ROWS = 50_000


class PilotDataError(ValueError):
    """Raised when an upload cannot be processed at all."""


def parse_and_validate(csv_text: str) -> dict:
    reader = csv.DictReader(io.StringIO(csv_text))
    if reader.fieldnames is None:
        raise PilotDataError("CSV file is empty or has no header row.")
    headers = {h.strip().lower() for h in reader.fieldnames if h}
    forbidden = headers & FORBIDDEN_COLUMNS
    if forbidden:
        raise PilotDataError(
            "Patient-identifiable columns are not accepted: "
            + ", ".join(sorted(forbidden))
            + ". Upload aggregate district/week counts only."
        )
    missing = REQUIRED_COLUMNS - headers
    if missing:
        raise PilotDataError(
            "Missing required columns: " + ", ".join(sorted(missing))
        )

    accepted: list[dict] = []
    quarantined: list[dict] = []
    seen: set[tuple[str, str, str]] = set()

    for line_no, raw in enumerate(reader, start=2):
        if line_no - 1 > MAX_ROWS:
            raise PilotDataError(f"Upload exceeds {MAX_ROWS} rows.")
        row = {(k or "").strip().lower(): (v or "").strip() for k, v in raw.items()}
        reasons: list[str] = []

        district = row.get("district", "")
        disease = row.get("disease", "").upper()
        if not district:
            reasons.append("district is empty")
        if not disease:
            reasons.append("disease is empty")

        week_start = None
        try:
            week_start = date.fromisoformat(row.get("week_start", ""))
        except ValueError:
            reasons.append("week_start must be an ISO date (YYYY-MM-DD)")

        cases = None
        try:
            cases = int(row.get("cases", ""))
            if cases < 0:
                reasons.append("cases must be >= 0")
        except ValueError:
            reasons.append("cases must be a whole number")

        deaths = 0
        if row.get("deaths"):
            try:
                deaths = int(row["deaths"])
                if deaths < 0:
                    reasons.append("deaths must be >= 0")
                elif cases is not None and deaths > cases:
                    reasons.append("deaths cannot exceed cases")
            except ValueError:
                reasons.append("deaths must be a whole number")

        key = (district.lower(), disease, row.get("week_start", ""))
        if not reasons and key in seen:
            reasons.append("duplicate district/disease/week_start row")
        seen.add(key)

        if reasons:
            quarantined.append({"line": line_no, "reasons": reasons, "row": row})
        else:
            accepted.append(
                {
                    "district": district,
                    "disease": disease,
                    "week_start": week_start.isoformat(),
                    "cases": cases,
                    "deaths": deaths,
                }
            )

    return {"accepted": accepted, "quarantined": quarantined}


def backtest_alerts(accepted: list[dict], baseline_weeks: int = 4) -> list[dict]:
    """Flag weeks where cases exceed mean + 2 SD of the previous baseline weeks."""
    series: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for row in accepted:
        series[(row["district"], row["disease"])].append(row)

    alerts: list[dict] = []
    for (district, disease), rows in sorted(series.items()):
        rows.sort(key=lambda r: r["week_start"])
        counts = [r["cases"] for r in rows]
        for i, row in enumerate(rows):
            if i < baseline_weeks:
                continue
            baseline = counts[i - baseline_weeks : i]
            mean = statistics.fmean(baseline)
            sd = statistics.pstdev(baseline)
            threshold = mean + 2 * sd
            if row["cases"] > threshold and row["cases"] > mean:
                alerts.append(
                    {
                        "district": district,
                        "disease": disease,
                        "week_start": row["week_start"],
                        "cases": row["cases"],
                        "baseline_mean": round(mean, 2),
                        "threshold": round(threshold, 2),
                    }
                )
    return alerts


def summarise(result: dict) -> dict:
    accepted = result["accepted"]
    return {
        "accepted_rows": len(accepted),
        "quarantined_rows": len(result["quarantined"]),
        "districts": sorted({r["district"] for r in accepted}),
        "diseases": sorted({r["disease"] for r in accepted}),
        "total_cases": sum(r["cases"] for r in accepted),
        "total_deaths": sum(r["deaths"] for r in accepted),
        "alerts": backtest_alerts(accepted),
    }
