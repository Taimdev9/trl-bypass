"""Pydantic models for all request / response bodies."""

from pydantic import BaseModel, Field

from .config import settings


class BypassRequest(BaseModel):
    url: str = Field(..., min_length=1, max_length=settings.max_url_length)


class BulkBypassRequest(BaseModel):
    urls: list[str] = Field(
        ..., min_length=1, max_length=settings.max_bulk_items
    )


class BypassResponse(BaseModel):
    success: bool
    url: str
    provider: str | None = None
    message: str
    final_url: str | None = None


class HealthResponse(BaseModel):
    status: str
    app: str
    version: str
    database: str = "unknown"


class ProviderInfo(BaseModel):
    name: str
    category: str
    status: str
    description: str
    supported_hosts: list[str]


class CreateKeyRequest(BaseModel):
    user_id: str = Field(..., min_length=1, max_length=128)
    label: str = Field("", max_length=256)
    can_bulk: bool = False


class CreatedKeyResponse(BaseModel):
    id: int
    raw_key: str
    key_prefix: str
    user_id: str
    label: str
    can_bulk: bool


class KeyInfo(BaseModel):
    id: int
    key_prefix: str
    user_id: str
    label: str
    is_active: int
    can_bulk: int
    created_at: str | None = None
    last_used_at: str | None = None
