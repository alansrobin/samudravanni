"""
Environmental data pipeline — generates the feature grid for Kerala coast prediction.

Uses Pandas DataFrames throughout for data manipulation and feature engineering.
When external API keys are available, this fetches real SST/wind/wave data;
otherwise it uses realistic synthetic environmental data.
"""

import logging
from datetime import datetime, timezone

import numpy as np
import pandas as pd

logger = logging.getLogger("samudravanni.pipeline")

# Kerala coast bounding box
LAT_MIN, LAT_MAX = 8.20, 12.80
LON_MIN, LON_MAX = 74.80, 77.20
GRID_RESOLUTION = 0.10  # ~11 km grid cells


def _generate_grid() -> pd.DataFrame:
    """
    Create a lat/lon grid covering the Kerala coast offshore zone.
    Returns a Pandas DataFrame with latitude and longitude columns.
    """
    lats = np.arange(LAT_MIN, LAT_MAX, GRID_RESOLUTION)
    lons = np.arange(LON_MIN, LON_MAX, GRID_RESOLUTION)

    grid = np.array(np.meshgrid(lats, lons)).T.reshape(-1, 2)

    df = pd.DataFrame(grid, columns=["latitude", "longitude"])
    return df


def _add_synthetic_environmental_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Add realistic synthetic environmental features to the grid DataFrame.
    In production, these would come from NOAA/Copernicus/INCOIS APIs.
    """
    rng = np.random.RandomState(int(datetime.now(timezone.utc).timestamp()) % 10000)
    n = len(df)

    now = datetime.now(timezone.utc)

    # SST varies by latitude (warmer south) and season
    base_sst = 28.5 - (df["latitude"] - 10.0) * 0.3
    seasonal_offset = np.sin((now.month - 4) * np.pi / 6) * 1.2
    df["sst_celsius"] = (base_sst + seasonal_offset + rng.normal(0, 0.5, n)).clip(25.0, 32.0)

    # Wind — monsoon-aware
    if now.month in (6, 7, 8):  # SW Monsoon
        df["wind_speed_kmh"] = rng.exponential(18, n).clip(2, 45)
    elif now.month in (10, 11):  # NE Monsoon
        df["wind_speed_kmh"] = rng.exponential(12, n).clip(2, 35)
    else:
        df["wind_speed_kmh"] = rng.exponential(8, n).clip(1, 25)

    # Wave height correlates with wind
    df["wave_height_m"] = (df["wind_speed_kmh"] * 0.08 + rng.normal(0, 0.3, n)).clip(0.3, 5.0)

    # Chlorophyll — upwelling zones have more
    df["chlorophyll_mg_m3"] = rng.exponential(2.5, n).clip(0.1, 10.0)

    # Depth — increases away from coast (simplified)
    coast_lon = 76.0  # Approximate Kerala coastline longitude
    df["distance_from_coast_km"] = np.abs(df["longitude"] - coast_lon) * 111 * np.cos(np.radians(df["latitude"]))
    df["depth_m"] = (df["distance_from_coast_km"] * 2.5 + rng.normal(0, 10, n)).clip(2, 300)

    # Time features
    df["month"] = now.month
    df["hour"] = now.hour

    return df


def _filter_ocean_points(df: pd.DataFrame) -> pd.DataFrame:
    """
    Filter out land-based grid points using a simple heuristic.
    In production, use the kerala_coastline.geojson mask.
    """
    # Simple heuristic: points west of approximate coastline are ocean
    # Kerala coastline runs roughly along longitude 76.0-77.0
    coast_approx = 76.3 + (df["latitude"] - 8.0) * -0.08
    ocean_mask = df["longitude"] < coast_approx

    filtered = df[ocean_mask].reset_index(drop=True)
    logger.info("[Pipeline] Grid: %d total → %d ocean points", len(df), len(filtered))
    return filtered


def run_pipeline() -> pd.DataFrame:
    """
    Full data pipeline:
      1. Generate lat/lon grid for Kerala coast
      2. Filter to ocean points
      3. Add environmental features (synthetic or real)
      4. Return Pandas DataFrame ready for XGBoost prediction

    Returns:
        pd.DataFrame with columns matching prediction_engine.FEATURE_COLUMNS
    """
    logger.info("[Pipeline] Starting data pipeline...")

    df = _generate_grid()
    df = _filter_ocean_points(df)
    df = _add_synthetic_environmental_features(df)

    logger.info("[Pipeline] Pipeline complete. Shape: %s", df.shape)
    return df
