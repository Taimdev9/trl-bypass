def test_registry_has_implemented_and_planned():
    from app.providers.registry import registry

    providers = registry.get_all()
    statuses = {p.status.value for p in providers}
    categories = {p.category.value for p in providers}

    assert "implemented" in statuses
    assert "planned" in statuses
    assert "generic" in categories
    assert "key_systems" in categories
    assert "ad_link" in categories
    assert "paste_services" in categories


def test_passthrough_handles_example_com():
    from app.providers.registry import registry
    from app.providers.example import PassthroughProvider

    provider = registry.find_for("https://example.com/x")
    assert isinstance(provider, PassthroughProvider)


def test_generic_is_fallback():
    from app.providers.registry import registry

    fallback = registry.find_fallback()
    assert fallback is not None
    assert fallback.name == "generic_http"
    assert fallback.is_fallback is True


def test_planned_placeholder_detected():
    from app.providers.registry import registry

    p = registry.find_planned_for("https://placeholder-ads.example/x")
    assert p is not None
    assert p.status.value == "planned"


async def test_providers_endpoint(client):
    res = await client.get("/api/providers")
    assert res.status_code == 200
    data = res.json()
    names = {p["name"] for p in data}
    assert "passthrough" in names
    assert "generic_http" in names
    assert "placeholder_key_system" in names

    statuses = {p["status"] for p in data}
    assert "implemented" in statuses
    assert "planned" in statuses


async def test_generic_provider_follows_redirects(client, monkeypatch):
    """Mock DNS + HTTP to verify redirect-following without a real network."""
    import socket
    import httpx

    def fake_getaddrinfo(host, *args, **kwargs):
        return [(socket.AF_INET, socket.SOCK_STREAM, 6, "",
                 ("93.184.216.34", 0))]

    monkeypatch.setattr("app.security.socket.getaddrinfo", fake_getaddrinfo)

    from app.providers.registry import registry
    from app.providers.generic import GenericHttpProvider

    generic = next(
        p for p in registry.get_all() if isinstance(p, GenericHttpProvider)
    )

    def handler(request):
        if request.url.path == "/start":
            return httpx.Response(302, headers={"location": "/final"})
        return httpx.Response(200)

    transport = httpx.MockTransport(handler)
    original = generic._client_factory
    generic._client_factory = lambda: httpx.AsyncClient(transport=transport)

    try:
        res = await client.post(
            "/api/bypass/single",
            json={"url": "https://some-public.example.net/start"},
        )
    finally:
        generic._client_factory = original

    assert res.status_code == 200
    data = res.json()
    assert data["success"] is True
    assert data["provider"] == "generic_http"
    assert data["final_url"] == "https://some-public.example.net/final"