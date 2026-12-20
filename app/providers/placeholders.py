"""Planned providers — NOT implemented.

Registered in the registry so they appear in /api/providers with
status="planned" but no traffic is routed to them.
"""

from .base import (
    BaseProvider,
    BypassResult,
    ProviderCategory,
    ProviderStatus,
)


class _PlannedProvider(BaseProvider):
    status = ProviderStatus.PLANNED

    async def bypass(self, url: str) -> BypassResult:
        return BypassResult(
            success=False,
            url=url,
            provider=self.name,
            message=f"Provider '{self.name}' is planned but not implemented.",
        )


class PlaceholderKeyProvider(_PlannedProvider):
    name = "placeholder_key_system"
    category = ProviderCategory.KEY_SYSTEMS
    description = "Planned key-system provider (not implemented)."
    supported_hosts = ["placeholder-keys.example"]


class PlaceholderAdProvider(_PlannedProvider):
    name = "placeholder_ad_link"
    category = ProviderCategory.AD_LINK
    description = "Planned ad-link provider (not implemented)."
    supported_hosts = ["placeholder-ads.example"]


class PlaceholderPasteProvider(_PlannedProvider):
    name = "placeholder_paste"
    category = ProviderCategory.PASTE_SERVICES
    description = "Planned paste-service provider (not implemented)."
    supported_hosts = ["placeholder-paste.example"]
