"""SQLite persistence for dialogue state and conversation transcripts."""
from __future__ import annotations

import json
import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS sessions (
    session_id TEXT PRIMARY KEY,
    state_json TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS turns (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL,
    role TEXT NOT NULL,
    text TEXT NOT NULL,
    intent TEXT,
    confidence REAL,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_turns_session ON turns(session_id);
"""


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class SessionStore:
    def __init__(self, path: str = ":memory:"):
        if path != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(path, check_same_thread=False)
        self._lock = threading.Lock()
        with self._lock:
            self._conn.executescript(SCHEMA)

    def load(self, session_id: str) -> dict | None:
        with self._lock:
            row = self._conn.execute("SELECT state_json FROM sessions WHERE session_id = ?", (session_id,)).fetchone()
        return json.loads(row[0]) if row else None

    def save(self, session_id: str, state: dict) -> None:
        with self._lock, self._conn:
            self._conn.execute(
                "INSERT INTO sessions(session_id, state_json, updated_at) VALUES (?, ?, ?) "
                "ON CONFLICT(session_id) DO UPDATE SET state_json = excluded.state_json, updated_at = excluded.updated_at",
                (session_id, json.dumps(state), _now()))

    def delete(self, session_id: str) -> bool:
        with self._lock, self._conn:
            cur = self._conn.execute("DELETE FROM sessions WHERE session_id = ?", (session_id,))
            self._conn.execute("DELETE FROM turns WHERE session_id = ?", (session_id,))
        return cur.rowcount > 0

    def log_turn(self, session_id: str, role: str, text: str, intent: str | None = None,
                 confidence: float | None = None) -> None:
        with self._lock, self._conn:
            self._conn.execute(
                "INSERT INTO turns(session_id, role, text, intent, confidence, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (session_id, role, text, intent, confidence, _now()))

    def transcript(self, session_id: str) -> list[dict]:
        with self._lock:
            rows = self._conn.execute(
                "SELECT role, text, intent, confidence, created_at FROM turns WHERE session_id = ? ORDER BY id",
                (session_id,)).fetchall()
        return [dict(zip(("role", "text", "intent", "confidence", "created_at"), r)) for r in rows]
