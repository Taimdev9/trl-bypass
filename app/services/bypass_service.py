"""Bypass orchestration — chooses which provider handles a URL."""

from ..providers.base import BypassResult
from ..providers.registry import registry
from ..security import validate_url


async def process_url(url: str) -> BypassResult:
    # 1. Shape validation
    ok, msg = validate_url(url)
    if not ok:
        return BypassResult(
            success=False,
            url=url,
            provider=None,
            message=f"Invalid URL: {msg}",
        )

    # 2. Specific implemented provider
    provider = registry.find_for(url)
    if provider is not None:
        return await provider.bypass(url)

    # 3. Planned provider matches?
    planned = registry.find_planned_for(url)
    if planned is not None:
        return BypassResult(
            success=False,
            url=url,
            provider=planned.name,
            message=(
                f"Service '{planned.name}' is planned but not yet implemented."
            ),
        )

    # 4. Fallback provider
    fallback = registry.find_fallback()
    if fallback is not None:
        return await fallback.bypass(url)

    return BypassResult(
        success=False,
        url=url,
        provider=None,
        message="No provider available for this URL.",
    )
