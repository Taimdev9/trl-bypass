"""Shared pytest fixtures."""

import pytest_asyncio
from httpx import ASGITransport, AsyncClient


@pytest_asyncio.fixture
async def client(tmp_path, monkeypatch):
    """Isolated client with a fresh temporary DB and reset rate limiters."""
    db_path = tmp_path / "test.db"
    monkeypatch.setattr("app.database.DB_PATH", db_path)
    monkeypatch.setattr("app.config.settings.admin_token", None)

    from app.database import init_db
    from app.security import reset_rate_limiters

    init_db()
    reset_rate_limiters()

    from app.main import app

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


@pytest_asyncio.fixture
async def admin_client(tmp_path, monkeypatch):
    """Client with an admin token enabled."""
    db_path = tmp_path / "test.db"
    monkeypatch.setattr("app.database.DB_PATH", db_path)
    monkeypatch.setattr("app.config.settings.admin_token", "test_admin_token")

    from app.database import init_db
    from app.security import reset_rate_limiters

    init_db()
    reset_rate_limiters()

    from app.main import app

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c
