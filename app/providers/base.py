"""Provider contract — implement this to add a new provider."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import StrEnum
from typing import ClassVar
from urllib.parse import urlparse


class ProviderCategory(StrEnum):
    KEY_SYSTEMS = "key_systems"
    AD_LINK = "ad_link"
    PASTE_SERVICES = "paste_services"
    GENERIC = "generic"


class ProviderStatus(StrEnum):
    IMPLEMENTED = "implemented"
    PLANNED = "planned"
    UNAVAILABLE = "unavailable"


@dataclass
class BypassResult:
    success: bool
    url: str
    provider: str | None
    message: str
    final_url: str | None = None


class BaseProvider(ABC):
    """Abstract provider.

    Providers MUST NOT bypass advertising systems, CAPTCHAs, access keys,
    paywalls, or any mechanism designed to restrict access. Only legitimate
    URL resolution and public content extraction on permitted hosts are
    allowed.
    """

    name: str = "base"
    category: ProviderCategory = ProviderCategory.GENERIC
    status: ProviderStatus = ProviderStatus.PLANNED
    description: str = ""
    supported_hosts: ClassVar[list[str]] = []
    is_fallback: bool = False

    def can_handle(self, url: str) -> bool:
        try:
            host = urlparse(url).netloc.lower().split(":")[0]
        except Exception:
            return False
        if not host:
            return False
        hosts = type(self).supported_hosts or []
        return any(
            host == h.lower() or host.endswith("." + h.lower())
            for h in hosts
        )

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "category": self.category.value,
            "status": self.status.value,
            "description": self.description,
            "supported_hosts": list(type(self).supported_hosts or []),
        }

    @abstractmethod
    async def bypass(self, url: str) -> BypassResult:
        """Process one URL and return a result."""
