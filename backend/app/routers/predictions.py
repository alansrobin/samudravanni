"""
Prediction router — serves AI-generated fishing zones.
"""

import json
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.prediction_zone import PredictionZone

router = APIRouter(prefix="/api/prediction", tags=["predictions"])


class ZoneResponse(BaseModel):
    zone_id: str
    name: str
    coordinates: list
    center_lat: float
    center_lon: float
    probability: float
    safety_score: float
    safety_label: str
    sst_celsius: Optional[float] = None
    wind_speed_kmh: Optional[float] = None
    wave_height_m: Optional[float] = None
    expected_revenue_inr: Optional[float] = None
    fuel_cost_inr: Optional[float] = None
    net_profit_inr: Optional[float] = None
    economic_recommendation: Optional[str] = None
    model_version: Optional[str] = None


@router.get("/zones", response_model=List[ZoneResponse])
async def get_active_zones(db: AsyncSession = Depends(get_db)):
    """
    Return all active prediction zones.
    This is the primary data endpoint consumed by the PWA for the map view.
    Cached by the Service Worker for offline access.
    """
    result = await db.execute(
        select(PredictionZone).where(PredictionZone.active == True).order_by(PredictionZone.probability.desc())
    )
    zones = result.scalars().all()

    return [
        ZoneResponse(
            zone_id=z.zone_id,
            name=z.name,
            coordinates=json.loads(z.coordinates) if isinstance(z.coordinates, str) else z.coordinates,
            center_lat=z.center_lat,
            center_lon=z.center_lon,
            probability=z.probability,
            safety_score=z.safety_score,
            safety_label=z.safety_label,
            sst_celsius=z.sst_celsius,
            wind_speed_kmh=z.wind_speed_kmh,
            wave_height_m=z.wave_height_m,
            expected_revenue_inr=z.expected_revenue_inr,
            fuel_cost_inr=z.fuel_cost_inr,
            net_profit_inr=z.net_profit_inr,
            economic_recommendation=z.economic_recommendation,
            model_version=z.model_version,
        )
        for z in zones
    ]


@router.post("/run")
async def force_pipeline_run():
    """
    Force-run the prediction pipeline.
    In production, this would be admin-only.
    """
    try:
        from scheduler import run_prediction_pipeline
        await run_prediction_pipeline()
        return {"status": "success", "message": "Pipeline executed successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Pipeline failed: {str(e)}")
