"""Generic HTTP provider — resolves public redirects with SSRF protection."""

from urllib.parse import urljoin

import httpx

from ..config import settings
from ..security import is_safe_external_url
from .base import (
    BaseProvider,
    BypassResult,
    ProviderCategory,
    ProviderStatus,
)


class GenericHttpProvider(BaseProvider):
    name = "generic_http"
    category = ProviderCategory.GENERIC
    status = ProviderStatus.IMPLEMENTED
    description = (
        "Follows HTTP redirects for any public http/https URL "
        "(SSRF-protected)."
    )
    supported_hosts: list[str] = []
    is_fallback = True

    def __init__(self) -> None:
        self._client_factory = self._default_client

    def _default_client(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(
            timeout=settings.provider_http_timeout,
            follow_redirects=False,
            headers={"User-Agent": "TRLBypass/0.3 (+https://example.invalid)"},
        )

    def can_handle(self, url: str) -> bool:
        ok, _ = is_safe_external_url(url)
        return ok

    async def bypass(self, url: str) -> BypassResult:
        ok, msg = is_safe_external_url(url)
        if not ok:
            return BypassResult(
                success=False,
                url=url,
                provider=self.name,
                message=f"Blocked: {msg}",
            )

        current = url
        redirects = 0
        try:
            async with self._client_factory() as client:
                while redirects <= settings.provider_http_max_redirects:
                    response = await client.head(current, allow_redirects=False)
                    if response.status_code in (301, 302, 303, 307, 308):
                        location = response.headers.get("location")
                        if not location:
                            break
                        next_url = urljoin(current, location)
                        safe, reason = is_safe_external_url(next_url)
                        if not safe:
                            return BypassResult(
                                success=False,
                                url=url,
                                provider=self.name,
                                message=f"Redirect blocked: {reason}",
                                final_url=current,
                            )
                        current = next_url
                        redirects += 1
                    else:
                        break
        except httpx.TimeoutException:
            return BypassResult(
                success=False,
                url=url,
                provider=self.name,
                message="Request timed out",
            )
        except httpx.HTTPError as exc:
            return BypassResult(
                success=False,
                url=url,
                provider=self.name,
                message=f"HTTP error: {type(exc).__name__}",
            )

        return BypassResult(
            success=True,
            url=url,
            provider=self.name,
            message=f"Resolved after {redirects} redirect(s).",
            final_url=current,
        )
