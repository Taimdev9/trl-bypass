async def test_bypass_request_is_persisted(client):
    from app.database import _connect

    res = await client.post(
        "/api/bypass/single",
        json={"url": "https://example.com/persist"},
    )
    assert res.status_code == 200

    conn = _connect()
    try:
        row = conn.execute(
            "SELECT url, provider, status FROM bypass_requests "
            "WHERE url = ? ORDER BY id DESC LIMIT 1",
            ("https://example.com/persist",),
        ).fetchone()
    finally:
        conn.close()

    assert row is not None
    assert row["provider"] == "passthrough"
    assert row["status"] == "success"


async def test_failed_request_is_persisted(client):
    from app.database import _connect

    res = await client.post(
        "/api/bypass/single",
        json={"url": "ftp://bad/example"},
    )
    assert res.status_code == 200

    conn = _connect()
    try:
        row = conn.execute(
            "SELECT status FROM bypass_requests WHERE url = ? "
            "ORDER BY id DESC LIMIT 1",
            ("ftp://bad/example",),
        ).fetchone()
    finally:
        conn.close()

    assert row is not None
    assert row["status"] == "failed"


def test_init_db_creates_tables(tmp_path, monkeypatch):
    db_path = tmp_path / "fresh.db"
    monkeypatch.setattr("app.database.DB_PATH", db_path)

    from app.database import init_db, _connect

    init_db()
    conn = _connect()
    try:
        tables = {
            row[0]
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        }
    finally:
        conn.close()

    assert "api_keys" in tables
    assert "bypass_requests" in tables