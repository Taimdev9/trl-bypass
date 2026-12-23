import pytest


def test_validate_url_accepts_http():
    from app.security import validate_url
    ok, _ = validate_url("http://example.com")
    assert ok


def test_validate_url_accepts_https():
    from app.security import validate_url
    ok, _ = validate_url("https://example.com/path?q=1")
    assert ok


def test_validate_url_rejects_ftp():
    from app.security import validate_url
    ok, msg = validate_url("ftp://example.com")
    assert not ok
    assert "scheme" in msg.lower()


def test_validate_url_rejects_credentials():
    from app.security import validate_url
    ok, msg = validate_url("https://user:pass@example.com")
    assert not ok
    assert "credentials" in msg.lower()


def test_validate_url_rejects_missing_host():
    from app.security import validate_url
    ok, _ = validate_url("https:///path")
    assert not ok


@pytest.mark.parametrize("host", [
    "localhost",
    "127.0.0.1",
    "::1",
    "10.0.0.1",
    "192.168.1.1",
    "172.16.0.1",
    "169.254.1.1",
])
def test_is_public_host_blocks_private(host):
    from app.security import is_public_host
    ok, _ = is_public_host(host)
    assert not ok


def test_is_public_host_accepts_public_ip():
    from app.security import is_public_host
    ok, _ = is_public_host("8.8.8.8")
    assert ok


async def test_private_ip_url_is_blocked_by_provider(client):
    res = await client.post(
        "/api/bypass/single",
        json={"url": "http://127.0.0.1/admin"},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["success"] is False
    assert (
        "block" in data["message"].lower()
        or "private" in data["message"].lower()
    )


async def test_rate_limit_triggers_429(client):
    from app.security import get_single_limiter

    limiter = get_single_limiter()
    original_limit = limiter.limit
    limiter.limit = 2
    limiter.reset()

    try:
        for _ in range(2):
            res = await client.post(
                "/api/bypass/single",
                json={"url": "https://example.com/rl"},
            )
            assert res.status_code == 200

        res = await client.post(
            "/api/bypass/single",
            json={"url": "https://example.com/rl"},
        )
        assert res.status_code == 429
    finally:
        limiter.limit = original_limit
        limiter.reset()


async def test_oversized_request_is_413(client):
    from app.config import settings

    original = settings.max_request_size_bytes
    settings.max_request_size_bytes = 200

    try:
        big_payload = {"url": "https://example.com/" + "a" * 500}
        res = await client.post("/api/bypass/single", json=big_payload)
        assert res.status_code == 413
    finally:
        settings.max_request_size_bytes = original