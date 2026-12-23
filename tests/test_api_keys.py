def test_key_created_and_hashed(tmp_path, monkeypatch):
    db_path = tmp_path / "keys.db"
    monkeypatch.setattr("app.database.DB_PATH", db_path)

    from app.database import init_db, _connect
    from app.api_keys import create_key

    init_db()
    conn = _connect()
    try:
        created = create_key(
            conn, user_id="u1", label="test", can_bulk=True
        )
        raw = created["raw_key"]
        row = conn.execute(
            "SELECT key_hash FROM api_keys WHERE id = ?",
            (created["id"],),
        ).fetchone()
    finally:
        conn.close()

    assert raw.startswith("trl_")
    assert row["key_hash"] != raw
    assert len(row["key_hash"]) == 64


def test_key_validation_success(tmp_path, monkeypatch):
    db_path = tmp_path / "validate.db"
    monkeypatch.setattr("app.database.DB_PATH", db_path)

    from app.database import init_db, _connect
    from app.api_keys import create_key, validate_key

    init_db()
    conn = _connect()
    try:
        created = create_key(conn, user_id="u1", can_bulk=False)
        row = validate_key(conn, created["raw_key"])
    finally:
        conn.close()

    assert row is not None
    assert row["user_id"] == "u1"


def test_key_validation_rejects_bad_key(tmp_path, monkeypatch):
    db_path = tmp_path / "bad.db"
    monkeypatch.setattr("app.database.DB_PATH", db_path)

    from app.database import init_db, _connect
    from app.api_keys import validate_key

    init_db()
    conn = _connect()
    try:
        row = validate_key(conn, "trl_thisisnotarealkey")
    finally:
        conn.close()

    assert row is None


def test_key_revoke(tmp_path, monkeypatch):
    db_path = tmp_path / "revoke.db"
    monkeypatch.setattr("app.database.DB_PATH", db_path)

    from app.database import init_db, _connect
    from app.api_keys import create_key, validate_key, revoke_key

    init_db()
    conn = _connect()
    try:
        created = create_key(conn, user_id="u1", can_bulk=True)
        assert validate_key(conn, created["raw_key"]) is not None
        assert revoke_key(conn, created["id"]) is True
        assert validate_key(conn, created["raw_key"]) is None
    finally:
        conn.close()


async def test_admin_endpoints_disabled_without_token(client):
    res = await client.post(
        "/api/admin/keys",
        json={"user_id": "x"},
        headers={"Authorization": "Bearer whatever"},
    )
    assert res.status_code == 503


async def test_admin_endpoints_require_token(admin_client):
    res = await admin_client.post(
        "/api/admin/keys",
        json={"user_id": "x"},
        headers={"Authorization": "Bearer wrong"},
    )
    assert res.status_code == 401


async def test_admin_can_create_list_and_revoke(admin_client):
    headers = {"Authorization": "Bearer test_admin_token"}

    created = await admin_client.post(
        "/api/admin/keys",
        json={"user_id": "alice", "label": "primary", "can_bulk": True},
        headers=headers,
    )
    assert created.status_code == 200
    body = created.json()
    assert body["raw_key"].startswith("trl_")
    key_id = body["id"]

    listed = await admin_client.get("/api/admin/keys", headers=headers)
    assert listed.status_code == 200
    ids = [k["id"] for k in listed.json()]
    assert key_id in ids

    revoked = await admin_client.delete(
        f"/api/admin/keys/{key_id}", headers=headers
    )
    assert revoked.status_code == 200