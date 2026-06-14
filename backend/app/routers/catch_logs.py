"""
Catch logs router — CRUD for fish catch reports.
"""

from datetime import datetime, timezone
from typing import List, Optional

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.fisherman import Fisherman
from app.models.catch_log import CatchLog
from app.services.auth_service import get_current_user

router = APIRouter(prefix="/api/catch", tags=["catch"])


class CatchLogCreate(BaseModel):
    latitude: float
    longitude: float
    species: str = "Unknown"
    weight_kg: float = 0.0
    notes: str = ""
    client_id: Optional[str] = None  # For offline dedup
    timestamp: Optional[str] = None


class CatchLogResponse(BaseModel):
    id: int
    latitude: float
    longitude: float
    species: str
    weight_kg: float
    notes: str
    timestamp: str
    synced: bool


@router.post("/", response_model=CatchLogResponse, status_code=201)
async def create_catch(
    req: CatchLogCreate,
    user: Fisherman = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Log a fish catch. Supports client_id for offline deduplication."""
    # Dedup check
    if req.client_id:
        existing = await db.execute(
            select(CatchLog).where(CatchLog.client_id == req.client_id)
        )
        found = existing.scalar_one_or_none()
        if found:
            return _catch_response(found)

    ts = datetime.fromisoformat(req.timestamp) if req.timestamp else datetime.now(timezone.utc)

    log = CatchLog(
        fisherman_id=user.id,
        latitude=req.latitude,
        longitude=req.longitude,
        species=req.species,
        weight_kg=req.weight_kg,
        notes=req.notes,
        timestamp=ts,
        synced=True,
        client_id=req.client_id,
    )
    db.add(log)
    await db.commit()
    await db.refresh(log)

    return _catch_response(log)


@router.get("/", response_model=List[CatchLogResponse])
async def list_catches(
    user: Fisherman = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List all catches for the current user, newest first."""
    result = await db.execute(
        select(CatchLog)
        .where(CatchLog.fisherman_id == user.id)
        .order_by(CatchLog.timestamp.desc())
        .limit(100)
    )
    logs = result.scalars().all()
    return [_catch_response(log) for log in logs]


def _catch_response(log: CatchLog) -> CatchLogResponse:
    return CatchLogResponse(
        id=log.id,
        latitude=log.latitude,
        longitude=log.longitude,
        species=log.species,
        weight_kg=log.weight_kg,
        notes=log.notes,
        timestamp=log.timestamp.isoformat() if log.timestamp else "",
        synced=log.synced,
    )
