"""SQLite helper (stdlib only, no ORM)."""

import sqlite3
from pathlib import Path

from .config import settings

DB_PATH = Path(settings.database_path)


def _connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db() -> None:
    conn = _connect()
    try:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS api_keys (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                key_hash      TEXT NOT NULL UNIQUE,
                key_prefix    TEXT NOT NULL,
                user_id       TEXT NOT NULL,
                label         TEXT NOT NULL DEFAULT '',
                is_active     INTEGER NOT NULL DEFAULT 1,
                can_bulk      INTEGER NOT NULL DEFAULT 0,
                created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_used_at  TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS bypass_requests (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                url         TEXT NOT NULL,
                provider    TEXT,
                status      TEXT NOT NULL,
                result      TEXT,
                api_key_id  INTEGER,
                created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (api_key_id) REFERENCES api_keys(id)
            );

            CREATE INDEX IF NOT EXISTS idx_requests_created_at
                ON bypass_requests(created_at);
            CREATE INDEX IF NOT EXISTS idx_api_keys_hash
                ON api_keys(key_hash);
            """
        )
        conn.commit()
    finally:
        conn.close()


def get_db():
    conn = _connect()
    try:
        yield conn
    finally:
        conn.close()
