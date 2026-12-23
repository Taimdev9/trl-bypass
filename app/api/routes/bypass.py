"""Single and bulk bypass endpoints."""

from sqlite3 import Connection

from fastapi import APIRouter, Depends, HTTPException, Request, status

from ...api_keys import validate_key
from ...database import get_db
from ...schemas import BypassRequest, BypassResponse, BulkBypassRequest
from ...security import (
    client_key,
    get_bulk_limiter,
    get_single_limiter,
)
from ...services.bypass_service import process_url

router = APIRouter()


def _get_optional_auth(request: Request, db: Connection) -> dict | None:
    auth = request.headers.get("authorization", "")
    if not auth.lower().startswith("bearer "):
        return None
    raw = auth.split(" ", 1)[1].strip()
    if not raw:
        return None
    return validate_key(db, raw)


def _require_auth(request: Request, db: Connection) -> dict:
    row = _get_optional_auth(request, db)
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Valid API key required. Send 'Authorization: Bearer <key>'.",
        )
    return row


def _persist(
    db: Connection,
    url: str,
    provider: str | None,
    success: bool,
    message: str,
    api_key_id: int | None,
) -> None:
    db.execute(
        """
        INSERT INTO bypass_requests
            (url, provider, status, result, api_key_id)
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            url,
            provider,
            "success" if success else "failed",
            message,
            api_key_id,
        ),
    )


@router.post("/single", response_model=BypassResponse)
async def bypass_single(
    req: BypassRequest,
    request: Request,
    db: Connection = Depends(get_db),
) -> BypassResponse:
    api_key = _get_optional_auth(request, db)
    key_id = api_key["id"] if api_key else None

    limiter = get_single_limiter()
    if not limiter.check(client_key(request, key_id)):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded. Try again later.",
        )

    result = await process_url(req.url)
    _persist(
        db, req.url, result.provider, result.success,
        result.message, key_id,
    )
    db.commit()

    return BypassResponse(
        success=result.success,
        url=result.url,
        provider=result.provider,
        message=result.message,
        final_url=result.final_url,
    )


@router.post("/bulk", response_model=list[BypassResponse])
async def bypass_bulk(
    req: BulkBypassRequest,
    request: Request,
    db: Connection = Depends(get_db),
) -> list[BypassResponse]:
    api_key = _require_auth(request, db)
    if not api_key.get("can_bulk"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="API key does not have bulk permission.",
        )

    limiter = get_bulk_limiter()
    if not limiter.check(client_key(request, api_key["id"])):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Bulk rate limit exceeded.",
        )

    responses: list[BypassResponse] = []
    for url in req.urls:
        result = await process_url(url)
        _persist(
            db, url, result.provider, result.success,
            result.message, api_key["id"],
        )
        responses.append(
            BypassResponse(
                success=result.success,
                url=result.url,
                provider=result.provider,
                message=result.message,
                final_url=result.final_url,
            )
        )
    db.commit()
    return responses
