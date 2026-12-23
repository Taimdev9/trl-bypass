"""Admin endpoints for API key management.

Requires TRL_ADMIN_TOKEN to be set. Empty → endpoints disabled (503)."""

from sqlite3 import Connection

from fastapi import APIRouter, Depends, HTTPException, Request, status

from ...api_keys import create_key, list_keys, revoke_key
from ...config import settings
from ...database import get_db
from ...schemas import (
    CreatedKeyResponse,
    CreateKeyRequest,
    KeyInfo,
)

router = APIRouter()


def _require_admin(request: Request) -> None:
    if not settings.admin_token:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Admin endpoints are disabled (TRL_ADMIN_TOKEN not set).",
        )
    auth = request.headers.get("authorization", "")
    if not auth.lower().startswith("bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Admin bearer token required.",
        )
    token = auth.split(" ", 1)[1].strip()
    if token != settings.admin_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid admin token.",
        )


@router.post("/keys", response_model=CreatedKeyResponse)
async def create_api_key(
    req: CreateKeyRequest,
    request: Request,
    db: Connection = Depends(get_db),
) -> CreatedKeyResponse:
    _require_admin(request)
    created = create_key(
        db,
        user_id=req.user_id,
        label=req.label or "",
        can_bulk=req.can_bulk,
    )
    return CreatedKeyResponse(**created)


@router.get("/keys", response_model=list[KeyInfo])
async def list_api_keys(
    request: Request,
    db: Connection = Depends(get_db),
) -> list[KeyInfo]:
    _require_admin(request)
    return [KeyInfo(**k) for k in list_keys(db)]


@router.delete("/keys/{key_id}")
async def revoke_api_key(
    key_id: int,
    request: Request,
    db: Connection = Depends(get_db),
) -> dict:
    _require_admin(request)
    if not revoke_key(db, key_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Key not found.",
        )
    return {"success": True}
