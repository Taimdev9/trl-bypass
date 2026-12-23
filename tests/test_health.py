async def test_health_ok(client):
    res = await client.get("/api/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "ok"
    assert data["app"] == "TRL Bypass"
    assert data["database"] == "ok"
    assert "version" in data
