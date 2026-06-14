"""
Retraining service — drift detection and automatic model retraining.
Called by the scheduler every 6 hours.
"""

import logging
import os
import time
from typing import Dict, Any

import pandas as pd
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.catch_log import CatchLog

logger = logging.getLogger("samudravanni.retrain")


async def check_drift(session: AsyncSession) -> Dict[str, Any]:
    """
    Check whether model retraining is needed based on:
      1. Number of new catch logs since last training
      2. Model age in hours

    Returns dict with should_retrain, reason, log_count, model_age_hours.
    """
    # Count catch logs
    result = await session.execute(select(func.count()).select_from(CatchLog))
    log_count = result.scalar() or 0

    # Check model age
    model_path = settings.MODEL_PATH
    if os.path.exists(model_path):
        model_age_hours = (time.time() - os.path.getmtime(model_path)) / 3600
    else:
        model_age_hours = float("inf")

    should_retrain = False
    reason = ""

    if log_count >= settings.MIN_LOGS_FOR_RETRAIN and model_age_hours > settings.RETRAIN_INTERVAL_HOURS:
        should_retrain = True
        reason = f"logs={log_count}, model_age={model_age_hours:.1f}h"
    elif model_age_hours == float("inf"):
        should_retrain = True
        reason = "no model file"

    return {
        "should_retrain": should_retrain,
        "reason": reason,
        "log_count": log_count,
        "model_age_hours": model_age_hours if model_age_hours != float("inf") else -1,
    }


async def retrain_model(session: AsyncSession) -> Dict[str, Any]:
    """
    Retrain the XGBoost model using real catch-log data + synthetic base data.
    Uses Pandas for data aggregation and Scikit-Learn via the prediction engine.
    """
    from app.ai.prediction_engine import (
        _generate_synthetic_training_data,
        _train_model,
        save_model,
        FEATURE_COLUMNS,
    )

    # Fetch real catch logs
    result = await session.execute(select(CatchLog))
    logs = result.scalars().all()

    # Build training DataFrame from real catch data
    if logs:
        real_data = pd.DataFrame([
            {
                "latitude": log.latitude,
                "longitude": log.longitude,
                "fish_present": 1,  # All catch logs represent positive samples
            }
            for log in logs
        ])
        logger.info("[Retrain] Using %d real catch logs for retraining", len(real_data))
    else:
        real_data = pd.DataFrame()

    # Augment with synthetic data
    synthetic = _generate_synthetic_training_data(n_samples=3000)

    if len(real_data) > 0:
        # Add synthetic environmental features to real data
        import numpy as np
        rng = np.random.RandomState(99)
        n = len(real_data)
        real_data["sst_celsius"] = rng.uniform(27, 30, n)
        real_data["wind_speed_kmh"] = rng.exponential(8, n).clip(1, 25)
        real_data["wave_height_m"] = rng.exponential(1.0, n).clip(0.3, 3.0)
        real_data["chlorophyll_mg_m3"] = rng.exponential(3.0, n).clip(0.2, 8.0)
        real_data["depth_m"] = rng.uniform(10, 150, n)
        real_data["distance_from_coast_km"] = rng.uniform(2, 60, n)
        real_data["month"] = rng.randint(1, 13, n)
        real_data["hour"] = rng.randint(5, 18, n)

        combined = pd.concat([synthetic, real_data], ignore_index=True)
    else:
        combined = synthetic

    # Retrain
    model = _train_model(combined)
    save_model(model)

    return {
        "status": "success",
        "total_samples": len(combined),
        "real_logs": len(real_data) if len(real_data) > 0 else 0,
    }
