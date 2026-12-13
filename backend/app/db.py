"""Database connection: Supabase Postgres when DATABASE_URL is set, local SQLite otherwise.

The free demo server's disk is wiped on every restart, so applications are kept in Supabase
(Postgres) when it is configured. If Supabase is not configured or cannot be reached at start-up,
the app falls back to SQLite so a demo never breaks. store.py writes plain SQL with "?" placeholders;
this module adapts it for Postgres.
"""
from __future__ import annotations

import logging
import os
import sqlite3
from pathlib import Path

log = logging.getLogger("saathi.db")

_pool = None
BACKEND = "sqlite"


class Row(tuple):
    """A result row usable both as row[0] and row["column"], like sqlite3.Row."""

    def __new__(cls, names, values):
        r = super().__new__(cls, values)
        r._names = names
        return r

    def __getitem__(self, k):
        if isinstance(k, str):
            return tuple.__getitem__(self, self._names.index(k))
        return tuple.__getitem__(self, k)

    def keys(self):
        return list(self._names)


def _row_factory(cursor):
    names = [d.name for d in (cursor.description or [])]
    return lambda values: Row(names, values)


class _PgConn:
    """Minimal sqlite3-style wrapper: execute() returns a cursor; commits on success."""

    def __init__(self, pool):
        self._pool = pool
        self._cm = None
        self._conn = None

    def __enter__(self):
        self._cm = self._pool.connection()
        self._conn = self._cm.__enter__()
        return self

    def __exit__(self, *exc):
        return self._cm.__exit__(*exc)  # the pool commits on success, rolls back on error

    def execute(self, sql, params=()):
        cur = self._conn.cursor(row_factory=_row_factory)
        cur.execute(sql.replace("?", "%s"), params)
        return cur


def init_postgres() -> bool:
    """Connect to Supabase if DATABASE_URL is set. Returns True when Postgres is in use."""
    global _pool, BACKEND
    url = os.getenv("DATABASE_URL", "").strip()
    if not url:
        return False
    try:
        from psycopg_pool import ConnectionPool
        pool = ConnectionPool(url, min_size=1, max_size=4, timeout=10, open=True,
                              kwargs={"autocommit": False, "prepare_threshold": None, "connect_timeout": 10})
        with pool.connection() as c:
            c.execute(
                """CREATE TABLE IF NOT EXISTS applications (
                    id TEXT PRIMARY KEY, created DOUBLE PRECISION, lang TEXT, scheme TEXT,
                    data TEXT, docs TEXT, status TEXT, reason TEXT, channel TEXT, portal_ref TEXT,
                    operator_at DOUBLE PRECISION, consent_at DOUBLE PRECISION, office_id TEXT,
                    visit_at DOUBLE PRECISION, queue_no INTEGER)""")
            c.execute(
                """CREATE TABLE IF NOT EXISTS events (
                    ts DOUBLE PRECISION, session TEXT, type TEXT, lang TEXT, scheme TEXT,
                    field TEXT, detail TEXT, ms INTEGER)""")
            for col, typ in (("channel", "TEXT"), ("portal_ref", "TEXT"), ("operator_at", "DOUBLE PRECISION"),
                             ("consent_at", "DOUBLE PRECISION"), ("office_id", "TEXT"),
                             ("visit_at", "DOUBLE PRECISION"), ("queue_no", "INTEGER")):
                c.execute(f"ALTER TABLE applications ADD COLUMN IF NOT EXISTS {col} {typ}")
            c.execute("CREATE INDEX IF NOT EXISTS events_type ON events (type)")
        _pool, BACKEND = pool, "supabase"
        log.info("database: Supabase Postgres")
        return True
    except Exception as e:  # never break the app: fall back to SQLite
        log.warning("Supabase not reachable, using SQLite: %s", type(e).__name__)
        _pool, BACKEND = None, "sqlite"
        return False


def connect(sqlite_path: Path, init_sqlite):
    """A connection for one unit of work: Supabase if configured, else SQLite (initialised by store)."""
    if _pool is not None:
        return _PgConn(_pool)
    c = sqlite3.connect(sqlite_path)
    c.row_factory = sqlite3.Row
    init_sqlite(c)
    return c
