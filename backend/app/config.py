"""
Application configuration — reads from .env via pydantic-settings.
"""

from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    # ── Database ──────────────────────────────────────────────────────────
    DATABASE_URL: str = "sqlite+aiosqlite:///./samudravanni.db"

    # ── JWT Auth ──────────────────────────────────────────────────────────
    SECRET_KEY: str = "change_me_to_a_random_secret_key_at_least_32_chars"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 10080  # 7 days

    # ── External Environmental APIs ───────────────────────────────────────
    NOAA_API_KEY: str = ""
    COPERNICUS_USER: str = ""
    COPERNICUS_PASSWORD: str = ""
    IMD_API_KEY: str = ""
    INCOIS_API_KEY: str = ""

    # ── Server ────────────────────────────────────────────────────────────
    BACKEND_HOST: str = "0.0.0.0"
    BACKEND_PORT: int = 8000

    # ── AI Model ──────────────────────────────────────────────────────────
    MODEL_PATH: str = str(Path(__file__).parent / "ai" / "xgb_model.pkl")
    RETRAIN_INTERVAL_HOURS: float = 24.0
    MIN_LOGS_FOR_RETRAIN: int = 50

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
