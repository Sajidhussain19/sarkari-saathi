"""SQLite storage for prepared applications and anonymous metrics.

Sarkari Saathi never submits to a government portal itself. An application is
"prepared" here; a MeeSeva / CSC operator opens it (by tracking ID or QR code),
checks the original documents and submits it on the official portal, then
records the portal's reference number. Full Aadhaar numbers are never stored:
they are validated during the conversation and only the last four digits are kept.
"""
from __future__ import annotations

import json
import os
import secrets
import shutil
import sqlite3
import time
from pathlib import Path

from . import db, offices

DATA_DIR = Path(os.getenv("DATA_DIR", "/data" if Path("/data").exists() else "./data"))
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB = DATA_DIR / "saathi.db"
RETENTION_DAYS = int(os.getenv("RETENTION_DAYS", "30"))

# prepared  -> ready, waiting at the MeeSeva / CSC counter
# submitted -> operator filed it on the official portal (portal_ref recorded)
# verification / approved / rejected -> later updates from the department
STATUSES = ("prepared", "submitted", "verification", "approved", "rejected")

_COLUMNS = {"channel": "TEXT", "portal_ref": "TEXT", "operator_at": "REAL", "consent_at": "REAL",
            "office_id": "TEXT", "visit_at": "REAL", "queue_no": "INTEGER"}


def _init_sqlite(c):
    c.execute(
        """CREATE TABLE IF NOT EXISTS applications (
            id TEXT PRIMARY KEY, created REAL, lang TEXT, scheme TEXT,
            data TEXT, docs TEXT, status TEXT, reason TEXT)"""
    )
    have = {r[1] for r in c.execute("PRAGMA table_info(applications)")}
    for col, typ in _COLUMNS.items():
        if col not in have:
            c.execute(f"ALTER TABLE applications ADD COLUMN {col} {typ}")
    c.execute(
        """CREATE TABLE IF NOT EXISTS events (
            ts REAL, session TEXT, type TEXT, lang TEXT, scheme TEXT, field TEXT, detail TEXT, ms INTEGER)"""
    )
    c.execute("CREATE TABLE IF NOT EXISTS availability (office_id TEXT PRIMARY KEY, day TEXT, start_min INTEGER, end_min INTEGER, updated REAL)")


def _conn():
    """Supabase Postgres when DATABASE_URL is set (survives restarts), local SQLite otherwise."""
    return db.connect(DB, _init_sqlite)


def new_id() -> str:
    # Easy to read aloud: SS-4 digits-4 digits, no letters to confuse
    return f"SS-{secrets.randbelow(9000) + 1000}-{secrets.randbelow(9000) + 1000}"


def mask_aadhaar(value: str | None) -> str | None:
    d = "".join(ch for ch in str(value or "") if ch.isdigit())
    return f"XXXXXXXX{d[-4:]}" if len(d) >= 4 else value


def booked(office_id: str) -> list[float]:
    """Visit times already given at this office that are still ahead."""
    with _conn() as c:
        return [r[0] for r in c.execute("SELECT visit_at FROM applications WHERE office_id=? AND status='prepared' AND visit_at>?",
                                        (office_id, time.time() - 3600))]


# ------------------------------------------------------------------ officer availability
def set_availability(office_id: str, start_min: int, end_min: int) -> None:
    """The officer/dealer says when they are available today, e.g. 16:00-17:00 (minutes after midnight, IST)."""
    day = offices.dt.datetime.now(offices.IST).date().isoformat()
    with _conn() as c:
        c.execute("DELETE FROM availability WHERE office_id=?", (office_id,))
        c.execute("INSERT INTO availability VALUES (?,?,?,?,?)", (office_id, day, start_min, end_min, time.time()))


def get_availability(office_id: str) -> dict | None:
    """Today's window for this office, with its 5-minute slots, or None if the officer has not set one."""
    with _conn() as c:
        r = c.execute("SELECT day, start_min, end_min FROM availability WHERE office_id=?", (office_id,)).fetchone()
    today = offices.dt.datetime.now(offices.IST).date()
    if not r or r[0] != today.isoformat():
        return None
    base = offices.dt.datetime.combine(today, offices.dt.time(), offices.IST).timestamp()
    start, end = base + r[1] * 60, base + r[2] * 60
    step = offices.RATION_MINUTES * 60
    slots = [start + i * step for i in range(int((end - start) // step))]
    with _conn() as c:
        taken = [x[0] for x in c.execute("SELECT visit_at FROM applications WHERE office_id=? AND visit_at>=? AND visit_at<?",
                                          (office_id, start, end))]
    return {"start": start, "end": end, "start_min": r[1], "end_min": r[2], "slots": slots, "booked": len(taken),
            "left": max(0, len(slots) - len(taken)), "minutes_per_person": offices.RATION_MINUTES}


def _clock(ts: float) -> str:
    t = offices.dt.datetime.fromtimestamp(ts, offices.IST)
    return f"{(t.hour % 12) or 12}:{t.minute:02d} {'AM' if t.hour < 12 else 'PM'}"


def _window_slot(c, office_id: str, win: dict) -> tuple[float | None, int | None]:
    """First free 5-minute slot in the officer's window that is not already past. (None, None) when full."""
    taken = {round(x[0]) for x in c.execute("SELECT visit_at FROM applications WHERE office_id=? AND visit_at>=? AND visit_at<?",
                                            (office_id, win["start"], win["end"]))}
    now = time.time()
    for i, t in enumerate(win["slots"]):
        if round(t) not in taken and t + offices.RATION_MINUTES * 60 > now:
            return t, i + 1
    return None, None


def next_visit(office_id: str, at_office: bool = False) -> float:
    return offices.estimate(office_id, booked(office_id), at_office=at_office)


def visit_info(a: dict, lang: str | None = None) -> dict | None:
    """Where and when the person should come, in their language."""
    oid = a.get("office_id") or ""
    L = lang or a.get("lang") or "en"
    if oid.startswith("shop:"):
        office = offices.shop_office(oid[5:], L)
    elif oid in offices.BY_ID:
        office = offices.public(offices.BY_ID[oid], L)
    else:
        return None
    if not a.get("visit_at"):
        if oid.startswith("shop:"):  # the officer's window was full when this person applied
            win = get_availability(oid)
            window = f'{_clock(win["start"])} - {_clock(win["end"])}' if win else ""
            return {"office": office, "full": True, "queue_no": None, "at": None, "when": None, "when_en": None, "window": window}
        return None
    return {"office": office, "at": a["visit_at"], "when": offices.when(a["visit_at"], L),
            "when_en": offices.when(a["visit_at"], "en"), "queue_no": a.get("queue_no")}


def create(lang: str, scheme: str, data: dict, docs: list[str], channel: str = "web", consent: bool = True,
           office_id: str | None = None) -> str:
    app_id = new_id()
    queue_no = None
    win = None
    shop = (data.get("ration_shop") or {}).get("value")
    if shop:  # ration pickup: the shop from the card, a place in its queue and a time
        office_id = f"shop:{shop}"
        win = get_availability(office_id)
        taken = booked(office_id)
        visit_at = offices.estimate_ration(taken, at_office=channel == "kiosk")
        queue_no = offices.queue_number(visit_at, taken)
    else:
        if office_id not in offices.BY_ID:
            office_id = offices.match((data.get("district") or {}).get("value"))
        visit_at = next_visit(office_id, at_office=channel == "kiosk")
    data = {k: dict(v) for k, v in data.items()}
    if "aadhaar" in data:
        data["aadhaar"]["value"] = mask_aadhaar(data["aadhaar"].get("value"))
        data["aadhaar"]["value_en"] = None
    purge_old()
    with _conn() as c:
        if shop:
            # Serialize allocation and insertion so concurrent requests cannot reuse a number.
            if db.BACKEND == "supabase":
                c.execute("SELECT pg_advisory_xact_lock(hashtext(?))", (office_id,))
            else:
                c.execute("BEGIN IMMEDIATE")
            day = offices.dt.datetime.fromtimestamp(visit_at, offices.IST).date()
            start = offices.dt.datetime.combine(day, offices.dt.time(), offices.IST).timestamp()
            end = start + 86400
            row = c.execute("SELECT COALESCE(MAX(queue_no), 0) FROM applications WHERE office_id=? AND visit_at>=? AND visit_at<?",
                            (office_id, start, end)).fetchone()
            queue_no = row[0] + 1
            if win:  # the officer said when they are available: one 5-minute slot each, then "full"
                visit_at, queue_no = _window_slot(c, office_id, win)
        c.execute(
            "INSERT INTO applications (id, created, lang, scheme, data, docs, status, reason, channel, consent_at, office_id, visit_at, queue_no) "
            "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (app_id, time.time(), lang, scheme, json.dumps(data, ensure_ascii=False), json.dumps(docs),
             "prepared", None, channel, time.time() if consent else None, office_id, visit_at, queue_no),
        )
    return app_id


def get(app_id: str) -> dict | None:
    with _conn() as c:
        row = c.execute("SELECT * FROM applications WHERE id=?", (app_id.strip().upper(),)).fetchone()
    if not row:
        return None
    d = dict(row)
    d["data"] = json.loads(d["data"])
    d["docs"] = json.loads(d["docs"])
    # Older rows used "submitted" for what is now "prepared".
    if d["status"] == "submitted" and not d.get("portal_ref"):
        d["status"] = "prepared"
    return d


def list_all(limit: int = 100) -> list[dict]:
    with _conn() as c:
        ids = [r["id"] for r in c.execute("SELECT id FROM applications ORDER BY created DESC LIMIT ?", (limit,))]
    return [get(i) for i in ids]


def set_status(app_id: str, status: str, reason: str | None, portal_ref: str | None = None) -> bool:
    if status not in STATUSES:
        return False
    with _conn() as c:
        if status == "submitted":
            cur = c.execute("UPDATE applications SET status=?, reason=?, portal_ref=?, operator_at=? WHERE id=?",
                            (status, reason, portal_ref, time.time(), app_id.upper()))
        else:
            cur = c.execute("UPDATE applications SET status=?, reason=? WHERE id=?", (status, reason, app_id.upper()))
    return cur.rowcount == 1


def save_doc(app_id: str, doc_id: str, content: bytes) -> str:
    folder = DATA_DIR / "docs" / app_id
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{doc_id}.jpg"
    path.write_bytes(content)
    return str(path)


def doc_path(app_id: str, doc_id: str) -> Path | None:
    p = DATA_DIR / "docs" / app_id.upper() / f"{doc_id}.jpg"
    return p if p.is_file() else None


def purge_old(days: int | None = None) -> int:
    """Delete applications (and their photos) older than the retention period."""
    cutoff = time.time() - 86400 * (RETENTION_DAYS if days is None else days)
    with _conn() as c:
        old = [r["id"] for r in c.execute("SELECT id FROM applications WHERE created < ?", (cutoff,))]
        c.execute("DELETE FROM applications WHERE created < ?", (cutoff,))
    for i in old:
        shutil.rmtree(DATA_DIR / "docs" / i, ignore_errors=True)
    return len(old)


# ------------------------------------------------------------------ impact metrics
EVENT_TYPES = {"start", "scheme", "eligible", "ineligible", "field_ok", "field_error", "typed", "submitted", "help"}
# Usage metering (cost observability): one row per paid API call, quantity in `detail`.
USAGE_TYPES = {"usage_stt_sec", "usage_tts_chars", "usage_llm_in", "usage_llm_out", "usage_call_sec", "usage_sms"}
EVENT_TYPES = set(EVENT_TYPES) | USAGE_TYPES


def usage(kind: str, qty: float, lang: str | None = None, session: str | None = None) -> None:
    """Record what a paid API call used (seconds, characters, tokens). Never breaks a call."""
    try:
        add_event(session, f"usage_{kind}", lang, None, None, f"{qty:.2f}", None)
    except Exception:
        pass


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
        helps = c.execute("SELECT COUNT(*) FROM events WHERE type='help'").fetchone()[0]
        caught = [{"field": r[0], "error": r[1], "count": r[2]} for r in c.execute(
            "SELECT field, detail, COUNT(*) n FROM events WHERE type='field_error' GROUP BY field, detail ORDER BY n DESC LIMIT 6")]
        rows = list(c.execute("SELECT status, portal_ref, channel FROM applications"))
    statuses: dict[str, int] = {}
    channels: dict[str, int] = {}
    for r in rows:
        st = "prepared" if r["status"] == "submitted" and not r["portal_ref"] else r["status"]
        statuses[st] = statuses.get(st, 0) + 1
        ch = r["channel"] or "web"
        channels[ch] = channels.get(ch, 0) + 1
    done = funnel["submitted"]
    return {
        "funnel": funnel,
        "completion_rate": round(done / funnel["start"], 3) if funnel["start"] else None,
        "unaided_rate": round(unaided / done, 3) if done else None,
        "median_minutes": round(sorted(times)[len(times) // 2] / 60000, 1) if times else None,
        "first_try_rate": round(ok / (ok + err), 3) if ok + err else None,
        "help_asked": helps,
        "errors_caught": caught,
        "by_language": by_lang,
        "by_scheme": by_scheme,
        "by_channel": channels,
        "applications": statuses,
    }


# ------------------------------------------------------------------ demo samples
_SAMPLES = [
    ("te", "ration_card", "phone", {
        "ration_shop": ("2104", None), "ration_card_no": ("281234567890", None),
        "head_name": ("రామయ్య", "Ramaiah"), "visitor_name": ("లక్ష్మమ్మ", "Lakshmamma")}),
    ("hi", "ration_card", "kiosk", {
        "ration_shop": ("2104", None), "ration_card_no": ("100245678123", None),
        "head_name": ("सुरेश कुमार", "Suresh Kumar"), "visitor_name": ("सुरेश कुमार", "Suresh Kumar")}),
]


def seed_samples_if_empty() -> int:
    """The free host forgets its disk on restart; keep the officer's desk from looking empty in a demo."""
    with _conn() as c:
        if c.execute("SELECT COUNT(*) FROM applications").fetchone()[0]:
            return 0
    for lang, scheme, channel, fields in _SAMPLES:
        create(lang, scheme, {k: {"value": v, "value_en": en} for k, (v, en) in fields.items()}, [], channel=channel)
    return len(_SAMPLES)
