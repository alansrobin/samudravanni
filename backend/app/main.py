"""
SamudraVaani — FastAPI application entry point.

AI-powered offshore fishing zone predictor for Kerala fishermen.
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import engine, Base

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s",
)
logger = logging.getLogger("samudravanni")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Startup / Shutdown lifecycle:
      1. Create database tables
      2. Pre-load XGBoost model
      3. Start APScheduler for 6-hour prediction pipeline
      4. Run initial prediction pipeline if no zones exist
    """
    # ── Startup ───────────────────────────────────────────────────────────
    logger.info("🌊 SamudraVaani starting up...")

    # Import all models so Base.metadata sees them
    import app.models  # noqa

    # Create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("[DB] Tables created / verified.")

    # Pre-load AI model
    from app.ai.prediction_engine import load_or_train_model
    load_or_train_model()

    # Start scheduler
    from scheduler import start_scheduler
    scheduler = start_scheduler()

    # Run initial pipeline if no active zones
    from app.database import AsyncSessionLocal
    from app.models.prediction_zone import PredictionZone
    from sqlalchemy import select, func

    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(func.count()).select_from(PredictionZone).where(PredictionZone.active == True)
        )
        zone_count = result.scalar() or 0

    if zone_count == 0:
        logger.info("[Startup] No active zones — running initial prediction pipeline...")
        from scheduler import run_prediction_pipeline
        await run_prediction_pipeline()

    logger.info("🌊 SamudraVaani ready! Zones available at /api/prediction/zones")

    yield

    # ── Shutdown ──────────────────────────────────────────────────────────
    scheduler.shutdown(wait=False)
    await engine.dispose()
    logger.info("🌊 SamudraVaani shut down.")


# ── App Instance ──────────────────────────────────────────────────────────────

app = FastAPI(
    title="SamudraVaani API",
    description="AI-powered offshore fishing zone predictor for Kerala fishermen",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS — allow frontend dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Register Routers ─────────────────────────────────────────────────────────

from app.routers import auth, predictions, catch_logs, sync

app.include_router(auth.router)
app.include_router(predictions.router)
app.include_router(catch_logs.router)
app.include_router(sync.router)


# ── Health Check ──────────────────────────────────────────────────────────────

@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "SamudraVaani API",
        "version": "1.0.0",
    }
