"""
Sync router — handles offline-queued data sync from the PWA.
"""

import json
from datetime import datetime, timezone
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.fisherman import Fisherman
from app.models.sync_queue import SyncQueueItem
from app.models.catch_log import CatchLog
from app.services.auth_service import get_current_user

router = APIRouter(prefix="/api/sync", tags=["sync"])


class SyncPushItem(BaseModel):
    action: str  # "catch_log"
    payload: dict
    client_id: str


class SyncPushRequest(BaseModel):
    items: List[SyncPushItem]


class SyncPushResponse(BaseModel):
    synced: int
    skipped: int
    errors: int


@router.post("/push", response_model=SyncPushResponse)
async def sync_push(
    req: SyncPushRequest,
    user: Fisherman = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Receive a batch of offline-queued actions from the PWA.
    Each item has a client_id for deduplication.
    """
    synced = 0
    skipped = 0
    errors = 0

    for item in req.items:
        try:
            # Check if already synced
            existing = await db.execute(
                select(SyncQueueItem).where(SyncQueueItem.client_id == item.client_id)
            )
            if existing.scalar_one_or_none():
                skipped += 1
                continue

            # Process the action
            if item.action == "catch_log":
                # Dedup catch log by client_id
                existing_catch = await db.execute(
                    select(CatchLog).where(CatchLog.client_id == item.client_id)
                )
                if not existing_catch.scalar_one_or_none():
                    catch = CatchLog(
                        fisherman_id=user.id,
                        latitude=item.payload.get("latitude", 0),
                        longitude=item.payload.get("longitude", 0),
                        species=item.payload.get("species", "Unknown"),
                        weight_kg=item.payload.get("weight_kg", 0),
                        notes=item.payload.get("notes", ""),
                        synced=True,
                        client_id=item.client_id,
                    )
                    db.add(catch)

            # Record in sync queue
            queue_item = SyncQueueItem(
                fisherman_id=user.id,
                action=item.action,
                payload=json.dumps(item.payload),
                client_id=item.client_id,
                synced_at=datetime.now(timezone.utc),
            )
            db.add(queue_item)
            synced += 1

        except Exception:
            errors += 1

    await db.commit()

    return SyncPushResponse(synced=synced, skipped=skipped, errors=errors)


@router.get("/status")
async def sync_status(user: Fisherman = Depends(get_current_user)):
    """Health check for sync service."""
    return {
        "status": "online",
        "user_id": user.id,
        "message": "Sync service ready",
    }
