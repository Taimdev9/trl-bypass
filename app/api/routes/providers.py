"""Provider listing endpoint."""

from fastapi import APIRouter

from ...providers.registry import registry
from ...schemas import ProviderInfo

router = APIRouter()


@router.get("", response_model=list[ProviderInfo])
async def list_providers() -> list[ProviderInfo]:
    return [ProviderInfo(**p.to_dict()) for p in registry.get_all()]
