"""Crowdsourced reports store (SQLite, stdlib only).

Powers the network effect: the reverse-lookup (`reported_count` on indicators) and the
"Scam of the Week" trends. Privacy by design — we store normalized indicators + verdict,
never the raw message body.
"""

from __future__ import annotations

import re
import sqlite3
import threading
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator

from app.config import get_settings
from app.schemas.autopsy import Indicator

_lock = threading.Lock()


def _db_path() -> Path:
    url = get_settings().database_url
    if url.startswith("sqlite:///"):
        return Path(url.replace("sqlite:///", "", 1)).resolve()
    return Path("./authentic.db").resolve()


@contextmanager
def _db() -> Iterator[sqlite3.Connection]:
    """A locked connection that always commits and closes (closing matters on Windows)."""
    with _lock:
        conn = sqlite3.connect(_db_path(), check_same_thread=False)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()


def init_db() -> None:
    with _db() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                indicator_type TEXT NOT NULL,
                indicator_value TEXT NOT NULL,   -- normalized for matching
                display_value  TEXT NOT NULL,    -- as the user saw it
                verdict TEXT,
                category TEXT,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute("CREATE INDEX IF NOT EXISTS idx_reports_value ON reports(indicator_value)")


def normalize(itype: str, value: str) -> str:
    """A comparable key so '+237 650 123 456' and '650123456' match."""
    v = value.strip().lower()
    if itype == "phone":
        digits = re.sub(r"\D", "", v)
        return digits[-9:] if len(digits) >= 9 else digits
    if itype in ("url", "domain"):
        return re.sub(r"^https?://", "", v).split("/")[0]
    return v


def add_report(
    indicators: list[Indicator],
    verdict: str | None = None,
    category: str | None = None,
) -> int:
    """Record reportable indicators. Returns the number of rows written."""
    init_db()
    now = datetime.now(timezone.utc).isoformat()
    rows = [
        (i.type, normalize(i.type, i.value), i.value, verdict, category, now)
        for i in indicators
        if i.type in ("phone", "url", "domain", "email", "account_name") and i.value.strip()
    ]
    if not rows:
        return 0
    with _db() as conn:
        conn.executemany(
            "INSERT INTO reports (indicator_type, indicator_value, display_value, verdict, category, created_at)"
            " VALUES (?, ?, ?, ?, ?, ?)",
            rows,
        )
    return len(rows)


def lookup_counts(indicators: list[Indicator]) -> dict[tuple[str, str], int]:
    """How many times each (type, normalized value) has been reported before."""
    init_db()
    out: dict[tuple[str, str], int] = {}
    with _db() as conn:
        for ind in indicators:
            key = normalize(ind.type, ind.value)
            if not key:
                continue
            row = conn.execute(
                "SELECT COUNT(*) AS n FROM reports WHERE indicator_type = ? AND indicator_value = ?",
                (ind.type, key),
            ).fetchone()
            out[(ind.type, ind.value)] = int(row["n"]) if row else 0
    return out


def trends(days: int = 7, limit: int = 10) -> list[dict]:
    """Most-reported indicators recently — the 'Scam of the Week' feed."""
    init_db()
    with _db() as conn:
        rows = conn.execute(
            """
            SELECT indicator_type, display_value, COUNT(*) AS reports,
                   MAX(created_at) AS last_seen
            FROM reports
            WHERE created_at >= datetime('now', ?)
            GROUP BY indicator_type, indicator_value
            ORDER BY reports DESC, last_seen DESC
            LIMIT ?
            """,
            (f"-{int(days)} days", limit),
        ).fetchall()
    return [
        {
            "type": r["indicator_type"],
            "value": r["display_value"],
            "reports": r["reports"],
            "last_seen": r["last_seen"],
        }
        for r in rows
    ]
