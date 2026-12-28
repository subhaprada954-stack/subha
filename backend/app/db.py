from __future__ import annotations

import json
import sqlite3
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class Database:
    """Lightweight thread-safe SQLite repository for sessions, turns, and escalations."""

    def __init__(self, db_path: Path) -> None:
        self._path = db_path
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self.init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self._path), check_same_thread=False)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA foreign_keys=ON;")
        return conn

    def init_schema(self) -> None:
        with self._lock:
            conn = self._connect()
            try:
                conn.executescript(
                    """
                    CREATE TABLE IF NOT EXISTS sessions (
                        id TEXT PRIMARY KEY,
                        channel TEXT NOT NULL,
                        caller_number TEXT,
                        language TEXT NOT NULL DEFAULT 'en',
                        plant_part TEXT,
                        entry_id TEXT,
                        condition_type TEXT,
                        condition_name TEXT,
                        urgency TEXT,
                        confidence_tier TEXT,
                        mode TEXT NOT NULL DEFAULT 'mock',
                        photo_data_url TEXT,
                        status TEXT NOT NULL DEFAULT 'active',
                        state_json TEXT,
                        created_at TEXT NOT NULL,
                        updated_at TEXT NOT NULL
                    );

                    CREATE TABLE IF NOT EXISTS turns (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        session_id TEXT NOT NULL,
                        role TEXT NOT NULL,
                        text TEXT NOT NULL,
                        meta_json TEXT,
                        created_at TEXT NOT NULL,
                        FOREIGN KEY (session_id) REFERENCES sessions(id) ON DELETE CASCADE
                    );

                    CREATE TABLE IF NOT EXISTS escalations (
                        id TEXT PRIMARY KEY,
                        session_id TEXT NOT NULL,
                        channel TEXT NOT NULL,
                        language TEXT NOT NULL,
                        reason TEXT NOT NULL,
                        urgency TEXT,
                        condition_name TEXT,
                        status TEXT NOT NULL DEFAULT 'open',
                        notes TEXT NOT NULL DEFAULT '',
                        created_at TEXT NOT NULL,
                        updated_at TEXT NOT NULL,
                        FOREIGN KEY (session_id) REFERENCES sessions(id) ON DELETE CASCADE
                    );
                    """
                )
                conn.commit()
            finally:
                conn.close()

    def create_or_get_session(
        self,
        *,
        session_id: str | None = None,
        channel: str = "web_voice",
        language: str = "en",
        caller_number: str | None = None,
        mode: str = "mock",
    ) -> str:
        sid = session_id or f"cs-{uuid.uuid4().hex[:10]}"
        now = utc_now()
        with self._lock:
            conn = self._connect()
            try:
                existing = conn.execute(
                    "SELECT id FROM sessions WHERE id = ?", (sid,)
                ).fetchone()
                if existing is None:
                    conn.execute(
                        """
                        INSERT INTO sessions (id, channel, caller_number, language, mode, status, created_at, updated_at)
                        VALUES (?, ?, ?, ?, ?, 'active', ?, ?)
                        """,
                        (sid, channel, caller_number, language, mode, now, now),
                    )
                    conn.commit()
                return sid
            finally:
                conn.close()

    def update_session(self, session_id: str, **fields: Any) -> None:
        if not fields:
            return
        allowed = {
            "channel",
            "caller_number",
            "language",
            "plant_part",
            "entry_id",
            "condition_type",
            "condition_name",
            "urgency",
            "confidence_tier",
            "mode",
            "photo_data_url",
            "status",
            "state_json",
        }
        updates = {k: v for k, v in fields.items() if k in allowed}
        if not updates:
            return
        updates["updated_at"] = utc_now()
        cols = ", ".join(f"{k} = ?" for k in updates.keys())
        vals = list(updates.values()) + [session_id]
        with self._lock:
            conn = self._connect()
            try:
                conn.execute(f"UPDATE sessions SET {cols} WHERE id = ?", vals)
                conn.commit()
            finally:
                conn.close()

    def get_session(self, session_id: str) -> dict[str, Any] | None:
        with self._lock:
            conn = self._connect()
            try:
                row = conn.execute(
                    "SELECT * FROM sessions WHERE id = ?", (session_id,)
                ).fetchone()
                if row is None:
                    return None
                data = dict(row)
                turns = conn.execute(
                    "SELECT role, text, meta_json, created_at FROM turns WHERE session_id = ? ORDER BY id ASC",
                    (session_id,),
                ).fetchall()
                data["turns"] = [
                    {
                        "role": t["role"],
                        "text": t["text"],
                        "meta": json.loads(t["meta_json"]) if t["meta_json"] else None,
                        "created_at": t["created_at"],
                    }
                    for t in turns
                ]
                return data
            finally:
                conn.close()

    def add_turn(
        self,
        session_id: str,
        role: str,
        text: str,
        meta: dict[str, Any] | None = None,
    ) -> None:
        now = utc_now()
        with self._lock:
            conn = self._connect()
            try:
                conn.execute(
                    """
                    INSERT INTO turns (session_id, role, text, meta_json, created_at)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (session_id, role, text, json.dumps(meta, ensure_ascii=False) if meta else None, now),
                )
                conn.execute(
                    "UPDATE sessions SET updated_at = ? WHERE id = ?",
                    (now, session_id),
                )
                conn.commit()
            finally:
                conn.close()

    def create_escalation(
        self,
        *,
        session_id: str,
        channel: str,
        language: str,
        reason: str,
        urgency: str | None = None,
        condition_name: str | None = None,
    ) -> str:
        eid = f"esc-{uuid.uuid4().hex[:8]}"
        now = utc_now()
        with self._lock:
            conn = self._connect()
            try:
                # Avoid duplicate open escalation for same session + reason
                dup = conn.execute(
                    "SELECT id FROM escalations WHERE session_id = ? AND reason = ? AND status = 'open'",
                    (session_id, reason),
                ).fetchone()
                if dup is not None:
                    return str(dup["id"])
                conn.execute(
                    """
                    INSERT INTO escalations
                    (id, session_id, channel, language, reason, urgency, condition_name, status, notes, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, 'open', '', ?, ?)
                    """,
                    (eid, session_id, channel, language, reason, urgency, condition_name, now, now),
                )
                conn.commit()
                return eid
            finally:
                conn.close()

    def list_sessions(
        self,
        *,
        channel: str | None = None,
        language: str | None = None,
        urgency: str | None = None,
        condition_type: str | None = None,
        limit: int = 100,
    ) -> list[dict[str, Any]]:
        clauses: list[str] = []
        params: list[Any] = []
        if channel:
            clauses.append("channel = ?")
            params.append(channel)
        if language:
            clauses.append("language = ?")
            params.append(language)
        if urgency:
            clauses.append("urgency = ?")
            params.append(urgency)
        if condition_type:
            clauses.append("condition_type = ?")
            params.append(condition_type)
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        params.append(min(max(limit, 1), 200))
        with self._lock:
            conn = self._connect()
            try:
                rows = conn.execute(
                    f"""
                    SELECT id, channel, caller_number, language, plant_part,
                           entry_id, condition_type, condition_name, urgency,
                           confidence_tier, mode, status, created_at, updated_at
                    FROM sessions
                    {where}
                    ORDER BY updated_at DESC
                    LIMIT ?
                    """,
                    params,
                ).fetchall()
                return [dict(r) for r in rows]
            finally:
                conn.close()

    def list_escalations(self, status: str | None = None) -> list[dict[str, Any]]:
        with self._lock:
            conn = self._connect()
            try:
                if status in {"open", "in_progress", "resolved"}:
                    rows = conn.execute(
                        "SELECT * FROM escalations WHERE status = ? ORDER BY updated_at DESC",
                        (status,),
                    ).fetchall()
                else:
                    rows = conn.execute(
                        "SELECT * FROM escalations ORDER BY CASE status WHEN 'open' THEN 0 WHEN 'in_progress' THEN 1 ELSE 2 END, updated_at DESC"
                    ).fetchall()
                return [dict(r) for r in rows]
            finally:
                conn.close()

    def update_escalation(self, escalation_id: str, status: str, notes: str) -> dict[str, Any] | None:
        now = utc_now()
        with self._lock:
            conn = self._connect()
            try:
                cur = conn.execute(
                    "UPDATE escalations SET status = ?, notes = ?, updated_at = ? WHERE id = ?",
                    (status, notes, now, escalation_id),
                )
                conn.commit()
                if cur.rowcount == 0:
                    return None
                row = conn.execute(
                    "SELECT * FROM escalations WHERE id = ?", (escalation_id,)
                ).fetchone()
                return dict(row) if row else None
            finally:
                conn.close()

    def get_dashboard_stats(self) -> dict[str, Any]:
        with self._lock:
            conn = self._connect()
            try:
                total_sessions = conn.execute("SELECT COUNT(*) FROM sessions").fetchone()[0]
                open_escalations = conn.execute(
                    "SELECT COUNT(*) FROM escalations WHERE status != 'resolved'"
                ).fetchone()[0]
                red_cases = conn.execute(
                    "SELECT COUNT(*) FROM sessions WHERE urgency = 'red'"
                ).fetchone()[0]
                disease_count = conn.execute(
                    "SELECT COUNT(*) FROM sessions WHERE condition_type = 'disease'"
                ).fetchone()[0]
                pest_count = conn.execute(
                    "SELECT COUNT(*) FROM sessions WHERE condition_type = 'pest'"
                ).fetchone()[0]
                top_rows = conn.execute(
                    """
                    SELECT condition_name, condition_type, COUNT(*) AS count
                    FROM sessions
                    WHERE condition_name IS NOT NULL AND condition_name != ''
                    GROUP BY condition_name, condition_type
                    ORDER BY count DESC
                    LIMIT 5
                    """
                ).fetchall()
                by_channel_rows = conn.execute(
                    "SELECT channel, COUNT(*) AS count FROM sessions GROUP BY channel"
                ).fetchall()
                by_lang_rows = conn.execute(
                    "SELECT language, COUNT(*) AS count FROM sessions GROUP BY language"
                ).fetchall()
                return {
                    "total_sessions": total_sessions,
                    "open_escalations": open_escalations,
                    "red_cases": red_cases,
                    "disease_count": disease_count,
                    "pest_count": pest_count,
                    "top_conditions": [dict(r) for r in top_rows],
                    "by_channel": {r["channel"]: r["count"] for r in by_channel_rows},
                    "by_language": {r["language"]: r["count"] for r in by_lang_rows},
                }
            finally:
                conn.close()
