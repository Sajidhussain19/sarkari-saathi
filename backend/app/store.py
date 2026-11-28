"""SQLite storage for applications (prototype: stands in for the state portal)."""
from __future__ import annotations

import json
import os
import secrets
import sqlite3
import time
from pathlib import Path

DATA_DIR = Path(os.getenv("DATA_DIR", "/data" if Path("/data").exists() else "./data"))
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB = DATA_DIR / "saathi.db"

STATUSES = ("submitted", "verification", "approved", "rejected")


def _conn():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    c.execute(
        """CREATE TABLE IF NOT EXISTS applications (
            id TEXT PRIMARY KEY, created REAL, lang TEXT, scheme TEXT,
            data TEXT, docs TEXT, status TEXT, reason TEXT)"""
    )
    c.execute(
        """CREATE TABLE IF NOT EXISTS events (
            ts REAL, session TEXT, type TEXT, lang TEXT, scheme TEXT, field TEXT, detail TEXT, ms INTEGER)"""
    )
    return c


def new_id() -> str:
    # Easy to read aloud: SS-4 digits-4 digits, no letters to confuse
    return f"SS-{secrets.randbelow(9000) + 1000}-{secrets.randbelow(9000) + 1000}"


def create(lang: str, scheme: str, data: dict, docs: list[str]) -> str:
    app_id = new_id()
    with _conn() as c:
        c.execute(
            "INSERT INTO applications VALUES (?,?,?,?,?,?,?,?)",
            (app_id, time.time(), lang, scheme, json.dumps(data, ensure_ascii=False), json.dumps(docs), "submitted", None),
        )
    return app_id


def get(app_id: str) -> dict | None:
    with _conn() as c:
        row = c.execute("SELECT * FROM applications WHERE id=?", (app_id.upper(),)).fetchone()
    if not row:
        return None
    d = dict(row)
    d["data"] = json.loads(d["data"])
    d["docs"] = json.loads(d["docs"])
    # Demo progression: submitted -> verification after 60 s, unless an officer set a status.
    if d["status"] == "submitted" and time.time() - d["created"] > 60:
        d["status"] = "verification"
    return d


def list_all(limit: int = 100) -> list[dict]:
    with _conn() as c:
        ids = [r["id"] for r in c.execute("SELECT id FROM applications ORDER BY created DESC LIMIT ?", (limit,))]
    return [get(i) for i in ids]


def set_status(app_id: str, status: str, reason: str | None) -> bool:
    if status not in STATUSES:
        return False
    with _conn() as c:
        cur = c.execute("UPDATE applications SET status=?, reason=? WHERE id=?", (status, reason, app_id.upper()))
    return cur.rowcount == 1


def save_doc(app_id: str, doc_id: str, content: bytes) -> str:
    folder = DATA_DIR / "docs" / app_id
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{doc_id}.jpg"
    path.write_bytes(content)
    return str(path)


# ------------------------------------------------------------------ impact metrics
EVENT_TYPES = {"start", "scheme", "eligible", "ineligible", "field_ok", "field_error", "typed", "submitted"}


def add_event(session, etype, lang, scheme, field, detail, ms):
    if etype not in EVENT_TYPES:
        return
    with _conn() as c:
        c.execute("INSERT INTO events VALUES (?,?,?,?,?,?,?,?)", (time.time(), session, etype, lang, scheme, field, detail, ms))


def metrics() -> dict:
    with _conn() as c:
        def sessions(etype):
            return c.execute("SELECT COUNT(DISTINCT session) FROM events WHERE type=?", (etype,)).fetchone()[0]

        funnel = {k: sessions(k) for k in ("start", "scheme", "eligible", "submitted")}
        times = [r[0] for r in c.execute("SELECT ms FROM events WHERE type='submitted' AND ms IS NOT NULL")]
        unaided = c.execute(
            "SELECT COUNT(DISTINCT session) FROM events WHERE type='submitted' AND session NOT IN "
            "(SELECT DISTINCT session FROM events WHERE type='typed')").fetchone()[0]
        by_lang = {r[0]: r[1] for r in c.execute(
            "SELECT lang, COUNT(DISTINCT session) FROM events WHERE type='submitted' GROUP BY lang")}
        by_scheme = {r[0]: r[1] for r in c.execute(
            "SELECT scheme, COUNT(DISTINCT session) FROM events WHERE type='submitted' GROUP BY scheme")}
        ok = c.execute("SELECT COUNT(*) FROM events WHERE type='field_ok'").fetchone()[0]
        err = c.execute("SELECT COUNT(*) FROM events WHERE type='field_error'").fetchone()[0]
        caught = [{"field": r[0], "error": r[1], "count": r[2]} for r in c.execute(
            "SELECT field, detail, COUNT(*) n FROM events WHERE type='field_error' GROUP BY field, detail ORDER BY n DESC LIMIT 6")]
        statuses = {r[0]: r[1] for r in c.execute("SELECT status, COUNT(*) FROM applications GROUP BY status")}
    done = funnel["submitted"]
    return {
        "funnel": funnel,
        "completion_rate": round(done / funnel["start"], 3) if funnel["start"] else None,
        "unaided_rate": round(unaided / done, 3) if done else None,
        "median_minutes": round(sorted(times)[len(times) // 2] / 60000, 1) if times else None,
        "first_try_rate": round(ok / (ok + err), 3) if ok + err else None,
        "errors_caught": caught,
        "by_language": by_lang,
        "by_scheme": by_scheme,
        "applications": statuses,
    }
