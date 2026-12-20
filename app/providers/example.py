"""Demo passthrough provider for example.com / example.org.

Validates the URL and returns it unchanged. No bypassing is performed —
exists to exercise the contract and tests.
"""

from ..security import validate_url
from .base import (
    BaseProvider,
    BypassResult,
    ProviderCategory,
    ProviderStatus,
)


class PassthroughProvider(BaseProvider):
    name = "passthrough"
    category = ProviderCategory.GENERIC
    status = ProviderStatus.IMPLEMENTED
    description = (
        "Returns example.com / example.org URLs unchanged (demo / test)."
    )
    supported_hosts = ["example.com", "example.org"]

    async def bypass(self, url: str) -> BypassResult:
        ok, msg = validate_url(url)
        if not ok:
            return BypassResult(
                success=False,
                url=url,
                provider=self.name,
                message=f"Invalid URL: {msg}",
            )
        return BypassResult(
            success=True,
            url=url,
            provider=self.name,
            message="Passthrough — URL returned unchanged.",
            final_url=url,
        )
