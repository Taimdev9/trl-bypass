"""Application settings loaded from environment variables (prefix TRL_)."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="TRL_",
        extra="ignore",
    )

    app_name: str = "TRL Bypass"
    app_version: str = "0.3.0"
    debug: bool = False
    host: str = "127.0.0.1"
    port: int = 8000
    database_path: str = "data/trl.db"
    cors_origins: list[str] = [
        "http://localhost:8000",
        "http://127.0.0.1:8000",
    ]

    # Request limits
    max_bulk_items: int = 100
    max_url_length: int = 2048
    max_request_size_bytes: int = 1024 * 1024

    # Rate limiting (per minute)
    rate_limit_per_minute: int = 60
    bulk_rate_limit_per_minute: int = 10

    # Admin token — empty string or None disables admin endpoints
    admin_token: str | None = None

    # Provider HTTP behaviour
    provider_http_timeout: float = 10.0
    provider_http_max_redirects: int = 5


settings = Settings()
