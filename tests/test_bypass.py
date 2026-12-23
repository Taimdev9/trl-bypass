async def test_single_passthrough(client):
    res = await client.post(
        "/api/bypass/single",
        json={"url": "https://example.com/page"},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["success"] is True
    assert data["provider"] == "passthrough"
    assert data["final_url"] == "https://example.com/page"


async def test_single_invalid_scheme(client):
    res = await client.post(
        "/api/bypass/single",
        json={"url": "ftp://example.com/file"},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["success"] is False
    assert "scheme" in data["message"].lower()


async def test_single_with_credentials_is_blocked(client):
    res = await client.post(
        "/api/bypass/single",
        json={"url": "https://user:pass@example.com/x"},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["success"] is False
    assert "credentials" in data["message"].lower()


async def test_single_planned_provider_reported(client):
    res = await client.post(
        "/api/bypass/single",
        json={"url": "https://placeholder-keys.example/abc"},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["success"] is False
    assert data["provider"] == "placeholder_key_system"
    assert "planned" in data["message"].lower()


async def test_single_missing_url_is_422(client):
    res = await client.post("/api/bypass/single", json={})
    assert res.status_code == 422


async def test_bulk_without_key_is_401(client):
    res = await client.post(
        "/api/bypass/bulk",
        json={"urls": ["https://example.com/a"]},
    )
    assert res.status_code == 401


async def test_bulk_with_valid_key(client, admin_client):
    headers = {"Authorization": "Bearer test_admin_token"}
    created = await admin_client.post(
        "/api/admin/keys",
        json={"user_id": "test", "label": "bulk", "can_bulk": True},
        headers=headers,
    )
    assert created.status_code == 200
    raw_key = created.json()["raw_key"]

    res = await client.post(
        "/api/bypass/bulk",
        json={"urls": [
            "https://example.com/a",
            "https://example.org/b",
        ]},
        headers={"Authorization": f"Bearer {raw_key}"},
    )
    assert res.status_code == 200
    data = res.json()
    assert len(data) == 2
    assert all(item["success"] for item in data)


async def test_bulk_key_without_bulk_permission_is_403(client, admin_client):
    headers = {"Authorization": "Bearer test_admin_token"}
    created = await admin_client.post(
        "/api/admin/keys",
        json={"user_id": "test", "can_bulk": False},
        headers=headers,
    )
    raw_key = created.json()["raw_key"]

    res = await client.post(
        "/api/bypass/bulk",
        json={"urls": ["https://example.com/a"]},
        headers={"Authorization": f"Bearer {raw_key}"},
    )
    assert res.status_code == 403