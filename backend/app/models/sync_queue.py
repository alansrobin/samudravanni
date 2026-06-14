"""
Sync queue model — stores offline-queued actions for background sync.
"""

from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from app.database import Base


class SyncQueueItem(Base):
    __tablename__ = "sync_queue"

    id = Column(Integer, primary_key=True, autoincrement=True)
    fisherman_id = Column(Integer, ForeignKey("fishermen.id"), nullable=False, index=True)
    action = Column(String(30), nullable=False)  # "catch_log", "profile_update"
    payload = Column(Text, nullable=False)  # JSON blob
    client_id = Column(String(64), unique=True, nullable=False)  # Dedup key
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    synced_at = Column(DateTime, nullable=True)
