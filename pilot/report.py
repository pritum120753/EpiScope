"""Weekly situation report (PDF) from validated aggregate pilot data."""

from __future__ import annotations

from datetime import date

from fpdf import FPDF

from pilot.ingest import backtest_alerts


def _latest_week_rows(accepted: list[dict]) -> list[dict]:
    latest: dict[tuple[str, str], dict] = {}
    for row in accepted:
        key = (row["district"], row["disease"])
        if key not in latest or row["week_start"] > latest[key]["week_start"]:
            latest[key] = row
    return sorted(latest.values(), key=lambda r: -r["cases"])


def build_weekly_report_pdf(result: dict, partner_name: str = "Pilot partner") -> bytes:
    accepted = result["accepted"]
    alerts = backtest_alerts(accepted)
    weeks = sorted({r["week_start"] for r in accepted})
    period = f"{weeks[0]} to {weeks[-1]}" if weeks else "no data"

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    pdf.set_font("helvetica", "B", 16)
    pdf.cell(0, 10, "EpiScope Weekly Situation Report", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("helvetica", "", 11)
    pdf.cell(0, 7, f"Partner: {partner_name}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 7, f"Period: {period}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 7, f"Generated: {date.today().isoformat()}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    pdf.set_font("helvetica", "B", 13)
    pdf.cell(0, 9, "Summary", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("helvetica", "", 11)
    pdf.cell(0, 7, f"Accepted rows: {len(accepted)}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(
        0, 7, f"Quarantined rows: {len(result['quarantined'])}",
        new_x="LMARGIN", new_y="NEXT",
    )
    pdf.cell(
        0, 7, f"Total cases: {sum(r['cases'] for r in accepted)}",
        new_x="LMARGIN", new_y="NEXT",
    )
    pdf.cell(
        0, 7, f"Total deaths: {sum(r['deaths'] for r in accepted)}",
        new_x="LMARGIN", new_y="NEXT",
    )
    pdf.ln(4)

    pdf.set_font("helvetica", "B", 13)
    pdf.cell(0, 9, "Latest week by district", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("helvetica", "B", 11)
    for title, width in (("District", 55), ("Disease", 35), ("Week", 35), ("Cases", 25), ("Deaths", 25)):
        pdf.cell(width, 7, title, border=1)
    pdf.ln()
    pdf.set_font("helvetica", "", 11)
    for row in _latest_week_rows(accepted):
        pdf.cell(55, 7, row["district"], border=1)
        pdf.cell(35, 7, row["disease"], border=1)
        pdf.cell(35, 7, row["week_start"], border=1)
        pdf.cell(25, 7, str(row["cases"]), border=1)
        pdf.cell(25, 7, str(row["deaths"]), border=1)
        pdf.ln()
    pdf.ln(4)

    pdf.set_font("helvetica", "B", 13)
    pdf.cell(0, 9, "Outbreak alerts (backtest)", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("helvetica", "", 11)
    if not alerts:
        pdf.cell(0, 7, "No alert weeks detected in this period.", new_x="LMARGIN", new_y="NEXT")
    for alert in alerts:
        pdf.cell(
            0,
            7,
            f"{alert['week_start']}  {alert['district']}  {alert['disease']}: "
            f"{alert['cases']} cases (baseline mean {alert['baseline_mean']}, "
            f"threshold {alert['threshold']})",
            new_x="LMARGIN",
            new_y="NEXT",
        )
    pdf.ln(6)
    pdf.set_font("helvetica", "I", 9)
    pdf.multi_cell(
        0,
        5,
        "Pilot report generated from aggregate partner data. Alerts use a simple "
        "mean + 2 SD rule over the previous 4 weeks and must be reviewed by "
        "public-health staff before operational decisions.",
    )
    return bytes(pdf.output())
