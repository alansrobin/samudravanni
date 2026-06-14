"""
Prediction zone model — AI-generated fishing zones with probability, safety, and economics.
"""

import json
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, Float, String, Text, DateTime, Boolean
from app.database import Base


class PredictionZone(Base):
    __tablename__ = "prediction_zones"

    id = Column(Integer, primary_key=True, autoincrement=True)
    zone_id = Column(String(30), unique=True, nullable=False, index=True)
    name = Column(String(120), nullable=False)

    # Geometry — stored as JSON string of [[lat, lon], ...]
    coordinates = Column(Text, nullable=False)
    center_lat = Column(Float, nullable=False)
    center_lon = Column(Float, nullable=False)

    # AI scores
    probability = Column(Float, nullable=False, default=0.0)
    safety_score = Column(Float, nullable=False, default=0.5)
    safety_label = Column(String(20), default="moderate")  # safe / moderate / dangerous

    # Environmental context
    sst_celsius = Column(Float, nullable=True)
    wind_speed_kmh = Column(Float, nullable=True)
    wave_height_m = Column(Float, nullable=True)

    # Economic layer
    expected_revenue_inr = Column(Float, nullable=True)
    fuel_cost_inr = Column(Float, nullable=True)
    net_profit_inr = Column(Float, nullable=True)
    economic_recommendation = Column(String(30), nullable=True)  # high / medium / low

    # Model provenance
    model_version = Column(String(30), nullable=True)

    # Lifecycle
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    @property
    def coords_list(self):
        """Parse JSON coordinates string into Python list."""
        return json.loads(self.coordinates) if self.coordinates else []
