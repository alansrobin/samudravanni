"""
APScheduler cron job — runs AI pipeline + drift-triggered retraining every 6 hours.
"""

import asyncio
import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger

logger = logging.getLogger("samudravanni.scheduler")


async def run_prediction_pipeline():
    """
    Full pipeline:
      1. Check drift → retrain if needed
      2. Fetch environmental data
      3. Run XGBoost prediction
      4. Generate zones (with economics + model version)
      5. Persist to DB (mark old zones inactive)
    """
    logger.info("[Scheduler] Starting prediction pipeline run...")
    try:
        from app.ai.data_pipeline import run_pipeline
        from app.ai.zone_generator import generate_zones
        from app.database import AsyncSessionLocal
        from app.models.prediction_zone import PredictionZone
        from app.services.retraining_service import check_drift, retrain_model
        from sqlalchemy import update, text

        async with AsyncSessionLocal() as session:
            # ── Step 1: Drift check + auto-retrain ────────────────────────
            drift = await check_drift(session)
            if drift["should_retrain"]:
                logger.info("[Scheduler] Drift detected (%s) — retraining model...", drift["reason"])
                retrain_result = await retrain_model(session)
                logger.info("[Scheduler] Retrain complete: %s", retrain_result)
            else:
                logger.info("[Scheduler] No drift (logs=%d, model_age=%.1fh) — skipping retrain.",
                            drift["log_count"], drift["model_age_hours"])

            # ── Step 2–4: Generate zones ───────────────────────────────────
            df = run_pipeline()
            zones = generate_zones(df)

            # Deactivate old zones
            await session.execute(update(PredictionZone).values(active=0))

            # Insert new zones with economic + version data
            for z in zones:
                zone = PredictionZone(
                    zone_id=z["zone_id"],
                    name=z["name"],
                    coordinates=z["coordinates"],
                    center_lat=z["center_lat"],
                    center_lon=z["center_lon"],
                    probability=z["probability"],
                    safety_score=z["safety_score"],
                    safety_label=z["safety_label"],
                    sst_celsius=z.get("sst_celsius"),
                    wind_speed_kmh=z.get("wind_speed_kmh"),
                    wave_height_m=z.get("wave_height_m"),
                    # Economic layer
                    expected_revenue_inr=z.get("expected_revenue_inr"),
                    fuel_cost_inr=z.get("fuel_cost_inr"),
                    net_profit_inr=z.get("net_profit_inr"),
                    economic_recommendation=z.get("economic_recommendation"),
                    # Model provenance
                    model_version=z.get("model_version"),
                    active=1,
                )
                session.add(zone)
            await session.commit()

        logger.info("[Scheduler] Pipeline complete. %d zones stored.", len(zones))

    except Exception as e:
        logger.error("[Scheduler] Pipeline failed: %s", e, exc_info=True)


def start_scheduler() -> AsyncIOScheduler:
    scheduler = AsyncIOScheduler()
    scheduler.add_job(
        run_prediction_pipeline,
        trigger=IntervalTrigger(hours=6),
        id="prediction_pipeline",
        name="AI Prediction Pipeline + Auto-Retrain",
        replace_existing=True,
        max_instances=1,
    )
    scheduler.start()
    logger.info("[Scheduler] Prediction pipeline + auto-retrain scheduled every 6 hours.")
    return scheduler
