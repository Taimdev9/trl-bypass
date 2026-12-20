"""API key creation, storage and validation (SHA-256 hashed)."""

import hashlib
import secrets
from datetime import datetime, timezone
from sqlite3 import Connection

_KEY_PREFIX_LEN = 8


def _hash(raw_key: str) -> str:
    return hashlib.sha256(raw_key.encode()).hexdigest()


def _generate() -> tuple[str, str, str]:
    raw_key = "trl_" + secrets.token_urlsafe(32)
    prefix_len = 4 + _KEY_PREFIX_LEN  # "trl_" + 8 chars
    return raw_key, _hash(raw_key), raw_key[:prefix_len]


def create_key(
    conn: Connection,
    user_id: str,
    label: str = "",
    can_bulk: bool = False,
) -> dict:
    raw_key, key_hash, key_prefix = _generate()
    cur = conn.execute(
        """
        INSERT INTO api_keys (key_hash, key_prefix, user_id, label, can_bulk)
        VALUES (?, ?, ?, ?, ?)
        """,
        (key_hash, key_prefix, user_id, label, 1 if can_bulk else 0),
    )
    conn.commit()
    return {
        "id": cur.lastrowid,
        "raw_key": raw_key,
        "key_prefix": key_prefix,
        "user_id": user_id,
        "label": label,
        "can_bulk": can_bulk,
    }


def validate_key(conn: Connection, raw_key: str) -> dict | None:
    """Return the key row when valid & active; updates last_used_at."""
    if not raw_key or not raw_key.startswith("trl_"):
        return None
    row = conn.execute(
        "SELECT * FROM api_keys WHERE key_hash = ?", (_hash(raw_key),)
    ).fetchone()
    if row is None or not row["is_active"]:
        return None
    conn.execute(
        "UPDATE api_keys SET last_used_at = ? WHERE id = ?",
        (datetime.now(timezone.utc).isoformat(), row["id"]),
    )
    conn.commit()
    return dict(row)


def revoke_key(conn: Connection, key_id: int) -> bool:
    cur = conn.execute(
        "UPDATE api_keys SET is_active = 0 WHERE id = ?", (key_id,)
    )
    conn.commit()
    return cur.rowcount > 0


def list_keys(conn: Connection) -> list[dict]:
    rows = conn.execute(
        """
        SELECT id, key_prefix, user_id, label, is_active, can_bulk,
               created_at, last_used_at
        FROM api_keys
        ORDER BY id DESC
        """
    ).fetchall()
    return [dict(r) for r in rows]
