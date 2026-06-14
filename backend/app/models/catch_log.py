"""
Catch log model — records fish catches reported by fishermen.
"""

from datetime import datetime, timezone
from sqlalchemy import Column, Integer, Float, String, DateTime, Boolean, ForeignKey
from app.database import Base


class CatchLog(Base):
    __tablename__ = "catch_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    fisherman_id = Column(Integer, ForeignKey("fishermen.id"), nullable=False, index=True)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    species = Column(String(100), default="Unknown")
    weight_kg = Column(Float, default=0.0)
    notes = Column(String(500), default="")
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    synced = Column(Boolean, default=True)
    client_id = Column(String(64), nullable=True, unique=True)  # Dedup key from offline queue
