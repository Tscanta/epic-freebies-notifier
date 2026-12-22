import sqlite3
from datetime import datetime, timezone

DB_PATH = "claims.db"

def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS claimed_games (
                offer_id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                url TEXT NOT NULL,
                status TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)

def is_claimed(offer_id: str) -> bool:
    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute(
            "SELECT status FROM claimed_games WHERE offer_id = ?",
            (offer_id,)
        ).fetchone()
        return row is not None and row[0] == "CLAIMED"

def record_status(offer_id: str, title: str, url: str, status: str):
    now = datetime.now(timezone.utc).isoformat()
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            INSERT INTO claimed_games (offer_id, title, url, status, updated_at)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(offer_id) DO UPDATE SET
                status = excluded.status,
                updated_at = excluded.updated_at
        """, (offer_id, title, url, status, now))