"""Health endpoint."""

from sqlite3 import Connection

from fastapi import APIRouter, Depends

from ...config import settings
from ...database import get_db
from ...schemas import HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health(db: Connection = Depends(get_db)) -> HealthResponse:
    try:
        db.execute("SELECT 1").fetchone()
        db_state = "ok"
    except Exception:
        db_state = "error"

    return HealthResponse(
        status="ok" if db_state == "ok" else "degraded",
        app=settings.app_name,
        version=settings.app_version,
        database=db_state,
    )
