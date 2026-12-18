"""Alert subscriptions and delivery (webhook + email) with de-duplication."""

from __future__ import annotations

import json
import os
import smtplib
import urllib.request
from email.message import EmailMessage
from urllib.parse import urlparse

from pilot.store import _audit, _connect, _now


def add_subscription(org_id: int, channel: str, target: str, actor_id: int) -> dict:
    if channel not in {"webhook", "email"}:
        raise ValueError("channel must be 'webhook' or 'email'")
    if channel == "webhook":
        parsed = urlparse(target)
        if parsed.scheme != "https" and parsed.hostname not in {
            "localhost", "127.0.0.1"
        }:
            raise ValueError("webhook URL must use https")
    if channel == "email" and "@" not in target:
        raise ValueError("email target must be a valid email address")
    with _connect() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS alert_subscriptions (
                id INTEGER PRIMARY KEY, org_id INTEGER NOT NULL,
                channel TEXT NOT NULL, target TEXT NOT NULL,
                created_at TEXT NOT NULL, UNIQUE(org_id, channel, target));
            CREATE TABLE IF NOT EXISTS alert_deliveries (
                id INTEGER PRIMARY KEY, org_id INTEGER NOT NULL,
                alert_key TEXT NOT NULL, channel TEXT NOT NULL,
                target TEXT NOT NULL, status TEXT NOT NULL,
                detail TEXT, created_at TEXT NOT NULL,
                UNIQUE(org_id, alert_key, channel, target));
            """
        )
        cur = conn.execute(
            "INSERT OR IGNORE INTO alert_subscriptions"
            " (org_id, channel, target, created_at) VALUES (?, ?, ?, ?)",
            (org_id, channel, target, _now()),
        )
        _audit(conn, org_id, actor_id, "subscription_added", f"{channel}: {target}")
        sub_id = cur.lastrowid
    return {"id": sub_id, "channel": channel, "target": target}


def list_subscriptions(org_id: int) -> list[dict]:
    with _connect() as conn:
        conn.executescript(
            "CREATE TABLE IF NOT EXISTS alert_subscriptions ("
            " id INTEGER PRIMARY KEY, org_id INTEGER NOT NULL,"
            " channel TEXT NOT NULL, target TEXT NOT NULL,"
            " created_at TEXT NOT NULL, UNIQUE(org_id, channel, target));"
        )
        rows = conn.execute(
            "SELECT id, channel, target, created_at FROM alert_subscriptions"
            " WHERE org_id = ? ORDER BY id",
            (org_id,),
        ).fetchall()
    return [dict(r) for r in rows]


def _send_webhook(target: str, payload: dict) -> None:
    request = urllib.request.Request(
        target,
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=5) as response:
        if response.status >= 300:
            raise RuntimeError(f"webhook returned {response.status}")


def _send_email(target: str, payload: dict) -> None:
    host = os.getenv("SMTP_HOST")
    if not host:
        raise RuntimeError("SMTP is not configured")
    message = EmailMessage()
    message["Subject"] = (
        f"EpiScope alert: {payload['district']} {payload['disease']} "
        f"{payload['week_start']}"
    )
    message["From"] = os.getenv("SMTP_FROM", "alerts@episcope.local")
    message["To"] = target
    message.set_content(
        f"Outbreak alert for {payload['district']} ({payload['disease']}), "
        f"week of {payload['week_start']}: {payload['cases']} cases "
        f"(baseline mean {payload['baseline_mean']}, "
        f"threshold {payload['threshold']}).\n\n"
        "Please review with public-health staff before operational decisions."
    )
    with smtplib.SMTP(host, int(os.getenv("SMTP_PORT", "587")), timeout=10) as smtp:
        if os.getenv("SMTP_STARTTLS", "1") == "1":
            smtp.starttls()
        username = os.getenv("SMTP_USERNAME")
        if username:
            smtp.login(username, os.getenv("SMTP_PASSWORD", ""))
        smtp.send_message(message)


def deliver_alerts(org_id: int, alerts: list[dict], sender=None) -> list[dict]:
    """Deliver each alert once per subscription; repeats are skipped."""
    subscriptions = list_subscriptions(org_id)
    results: list[dict] = []
    senders = sender or {"webhook": _send_webhook, "email": _send_email}
    with _connect() as conn:
        conn.executescript(
            "CREATE TABLE IF NOT EXISTS alert_deliveries ("
            " id INTEGER PRIMARY KEY, org_id INTEGER NOT NULL,"
            " alert_key TEXT NOT NULL, channel TEXT NOT NULL,"
            " target TEXT NOT NULL, status TEXT NOT NULL,"
            " detail TEXT, created_at TEXT NOT NULL,"
            " UNIQUE(org_id, alert_key, channel, target));"
        )
        for alert in alerts:
            alert_key = (
                f"{alert['district']}|{alert['disease']}|{alert['week_start']}"
            )
            for sub in subscriptions:
                existing = conn.execute(
                    "SELECT id FROM alert_deliveries WHERE org_id = ?"
                    " AND alert_key = ? AND channel = ? AND target = ?",
                    (org_id, alert_key, sub["channel"], sub["target"]),
                ).fetchone()
                if existing:
                    results.append({**sub, "alert_key": alert_key,
                                    "status": "duplicate_skipped"})
                    continue
                try:
                    senders[sub["channel"]](sub["target"], alert)
                    status, detail = "sent", ""
                except Exception as exc:  # delivery failure must not break uploads
                    status, detail = "failed", str(exc)[:300]
                conn.execute(
                    "INSERT INTO alert_deliveries (org_id, alert_key, channel,"
                    " target, status, detail, created_at)"
                    " VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (org_id, alert_key, sub["channel"], sub["target"],
                     status, detail, _now()),
                )
                results.append({**sub, "alert_key": alert_key, "status": status})
    return results
