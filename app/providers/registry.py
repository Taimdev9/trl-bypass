"""Provider registry — single place to register providers."""

from .base import BaseProvider, ProviderStatus
from .example import PassthroughProvider
from .generic import GenericHttpProvider
from .placeholders import (
    PlaceholderAdProvider,
    PlaceholderKeyProvider,
    PlaceholderPasteProvider,
)


class ProviderRegistry:
    def __init__(self) -> None:
        self._providers: list[BaseProvider] = []

    def register(self, provider: BaseProvider) -> None:
        self._providers.append(provider)

    def get_all(self) -> list[BaseProvider]:
        return list(self._providers)

    def find_for(self, url: str) -> BaseProvider | None:
        """First IMPLEMENTED, non-fallback provider matching the URL."""
        for p in self._providers:
            if p.status != ProviderStatus.IMPLEMENTED:
                continue
            if p.is_fallback:
                continue
            if p.can_handle(url):
                return p
        return None

    def find_planned_for(self, url: str) -> BaseProvider | None:
        for p in self._providers:
            if p.status == ProviderStatus.PLANNED and p.can_handle(url):
                return p
        return None

    def find_fallback(self) -> BaseProvider | None:
        for p in self._providers:
            if p.status == ProviderStatus.IMPLEMENTED and p.is_fallback:
                return p
        return None


registry = ProviderRegistry()
registry.register(PassthroughProvider())
registry.register(GenericHttpProvider())
registry.register(PlaceholderKeyProvider())
registry.register(PlaceholderAdProvider())
registry.register(PlaceholderPasteProvider())
