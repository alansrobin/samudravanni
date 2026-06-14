"""
Fisherman user model — represents a registered fisherman.
"""

from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, DateTime
from app.database import Base


class Fisherman(Base):
    __tablename__ = "fishermen"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(120), nullable=False)
    phone = Column(String(15), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    home_port = Column(String(120), default="Thiruvananthapuram")
    boat_type = Column(String(60), default="Vallam")
    language = Column(String(5), default="ml")  # ml = Malayalam, en = English
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
