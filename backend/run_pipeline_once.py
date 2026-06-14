"""One-shot script to force-run the AI prediction pipeline and populate the database."""
import asyncio
import logging
import sys
import os

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
sys.path.insert(0, os.path.dirname(__file__))


async def main():
    from app.database import engine, Base, AsyncSessionLocal
    import app.models.fisherman  # noqa
    import app.models.catch_log  # noqa
    import app.models.prediction_zone  # noqa
    import app.models.sync_queue  # noqa

    # Ensure tables exist
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("[OK] Database tables ready")

    # Load / train AI model
    from app.ai.prediction_engine import load_or_train_model
    load_or_train_model()
    print("[OK] AI model ready")

    # Run the pipeline
    from scheduler import run_prediction_pipeline
    await run_prediction_pipeline()
    print("[OK] Prediction pipeline complete")

    # Count stored zones
    from app.models.prediction_zone import PredictionZone
    from sqlalchemy import select, func
    async with AsyncSessionLocal() as s:
        result = await s.execute(
            select(func.count()).where(PredictionZone.active == 1)
        )
        count = result.scalar()
    print(f"[OK] {count} active zones now in database")


asyncio.run(main())
