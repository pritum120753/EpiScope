"""SQLite storage, organisations, users, API keys and audit log for pilots.

API keys are shown once at creation and stored only as SHA-256 hashes.
Every row is scoped to an organisation; users can never see another org's data.
"""

from __future__ import annotations

import hashlib
import os
import secrets
import sqlite3
from datetime import UTC, datetime
from pathlib import Path

ROLES = {"admin", "uploader", "viewer"}


def db_path() -> Path:
    return Path(os.getenv("EPISCOPE_DB_PATH", "data/pilot.db"))


def _connect() -> sqlite3.Connection:
    path = db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS organisations (
            id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE,
            created_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY, org_id INTEGER NOT NULL,
            email TEXT NOT NULL, role TEXT NOT NULL,
            api_key_hash TEXT NOT NULL UNIQUE, created_at TEXT NOT NULL,
            UNIQUE(org_id, email));
        CREATE TABLE IF NOT EXISTS uploads (
            id INTEGER PRIMARY KEY, org_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL, filename TEXT,
            accepted_rows INTEGER NOT NULL, quarantined_rows INTEGER NOT NULL,
            created_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS case_rows (
            id INTEGER PRIMARY KEY, org_id INTEGER NOT NULL,
            district TEXT NOT NULL, disease TEXT NOT NULL,
            week_start TEXT NOT NULL, cases INTEGER NOT NULL,
            deaths INTEGER NOT NULL DEFAULT 0,
            UNIQUE(org_id, district, disease, week_start));
        CREATE TABLE IF NOT EXISTS audit_log (
            id INTEGER PRIMARY KEY, org_id INTEGER, user_id INTEGER,
            action TEXT NOT NULL, detail TEXT, created_at TEXT NOT NULL);
        """
    )
    return conn


def _now() -> str:
    return datetime.now(UTC).isoformat()


def _hash_key(key: str) -> str:
    return hashlib.sha256(key.encode()).hexdigest()


def _audit(conn, org_id, user_id, action, detail=""):
    conn.execute(
        "INSERT INTO audit_log (org_id, user_id, action, detail, created_at)"
        " VALUES (?, ?, ?, ?, ?)",
        (org_id, user_id, action, detail, _now()),
    )


def create_org_with_admin(org_name: str, admin_email: str) -> dict:
    api_key = "epi_" + secrets.token_urlsafe(32)
    with _connect() as conn:
        cur = conn.execute(
            "INSERT INTO organisations (name, created_at) VALUES (?, ?)",
            (org_name, _now()),
        )
        org_id = cur.lastrowid
        cur = conn.execute(
            "INSERT INTO users (org_id, email, role, api_key_hash, created_at)"
            " VALUES (?, ?, 'admin', ?, ?)",
            (org_id, admin_email, _hash_key(api_key), _now()),
        )
        _audit(conn, org_id, cur.lastrowid, "org_created", org_name)
    return {"org_id": org_id, "org_name": org_name, "admin_email": admin_email,
            "api_key": api_key}


def authenticate(api_key: str | None) -> dict | None:
    if not api_key:
        return None
    with _connect() as conn:
        row = conn.execute(
            "SELECT u.id AS user_id, u.org_id, u.email, u.role, o.name AS org_name"
            " FROM users u JOIN organisations o ON o.id = u.org_id"
            " WHERE u.api_key_hash = ?",
            (_hash_key(api_key),),
        ).fetchone()
    return dict(row) if row else None


def create_user(org_id: int, email: str, role: str, actor_id: int) -> dict:
    if role not in ROLES:
        raise ValueError(f"role must be one of {sorted(ROLES)}")
    api_key = "epi_" + secrets.token_urlsafe(32)
    with _connect() as conn:
        conn.execute(
            "INSERT INTO users (org_id, email, role, api_key_hash, created_at)"
            " VALUES (?, ?, ?, ?, ?)",
            (org_id, email, role, _hash_key(api_key), _now()),
        )
        _audit(conn, org_id, actor_id, "user_created", f"{email} ({role})")
    return {"email": email, "role": role, "api_key": api_key}


def store_upload(org_id: int, user_id: int, filename: str, result: dict) -> dict:
    with _connect() as conn:
        cur = conn.execute(
            "INSERT INTO uploads (org_id, user_id, filename, accepted_rows,"
            " quarantined_rows, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (org_id, user_id, filename, len(result["accepted"]),
             len(result["quarantined"]), _now()),
        )
        upload_id = cur.lastrowid
        conn.executemany(
            "INSERT INTO case_rows (org_id, district, disease, week_start, cases, deaths)"
            " VALUES (?, ?, ?, ?, ?, ?)"
            " ON CONFLICT(org_id, district, disease, week_start)"
            " DO UPDATE SET cases = excluded.cases, deaths = excluded.deaths",
            [
                (org_id, r["district"], r["disease"], r["week_start"],
                 r["cases"], r["deaths"])
                for r in result["accepted"]
            ],
        )
        _audit(conn, org_id, user_id, "upload_stored",
               f"{filename}: {len(result['accepted'])} rows")
    return {"upload_id": upload_id, "stored_rows": len(result["accepted"])}


def list_case_rows(org_id: int) -> list[dict]:
    with _connect() as conn:
        rows = conn.execute(
            "SELECT district, disease, week_start, cases, deaths FROM case_rows"
            " WHERE org_id = ? ORDER BY district, disease, week_start",
            (org_id,),
        ).fetchall()
    return [dict(r) for r in rows]


def list_audit(org_id: int, limit: int = 100) -> list[dict]:
    with _connect() as conn:
        rows = conn.execute(
            "SELECT action, detail, created_at FROM audit_log"
            " WHERE org_id = ? ORDER BY id DESC LIMIT ?",
            (org_id, limit),
        ).fetchall()
    return [dict(r) for r in rows]
