"""
XGBoost prediction engine — loads, trains, and runs the fishing-zone prediction model.

ML Stack:
  - XGBoost: gradient-boosted decision trees for zone probability prediction
  - Pandas: DataFrame-based feature engineering and data pipeline
  - Scikit-Learn: train/test splitting, preprocessing, and evaluation metrics
"""

import logging
import pickle
import os
from pathlib import Path

import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, f1_score

from app.config import settings

logger = logging.getLogger("samudravanni.ai")

# ── Global model reference ────────────────────────────────────────────────────
_model: xgb.XGBClassifier | None = None
_model_version: str = "v0"

FEATURE_COLUMNS = [
    "latitude", "longitude",
    "sst_celsius", "wind_speed_kmh", "wave_height_m",
    "chlorophyll_mg_m3", "depth_m", "distance_from_coast_km",
    "month", "hour",
]


def _generate_synthetic_training_data(n_samples: int = 8000) -> pd.DataFrame:
    """
    Generate realistic synthetic training data modelling Kerala coast fishing patterns.
    Uses Pandas for DataFrame construction and feature engineering.

    The label generation uses smooth, continuous functions rather than hard thresholds
    to model the gradual relationship between environmental conditions and fish presence.
    This produces a more realistic probability landscape for the XGBoost model.

    Domain-calibrated environmental ranges for the Kerala coast:
      - SST: 25-32°C (optimal fish activity 27.5-29.5°C, Gaussian falloff)
      - Wind: 0-45 km/h (catch drops exponentially above 15 km/h)
      - Waves: 0.3-5.0 m (strong penalty above 2.5m)
      - Chlorophyll: 0.1-10.0 mg/m³ (logarithmic relationship with productivity)
      - Depth: 2-300m (pelagic species prefer 30-120m continental shelf)
      - Distance: 0.5-80km (artisanal boats optimal 8-35km offshore)
    """
    rng = np.random.RandomState(42)

    # Kerala coast bounding box
    lat = rng.uniform(8.20, 12.80, n_samples)
    lon = rng.uniform(74.80, 76.50, n_samples)  # Narrower — mostly ocean

    sst = rng.uniform(25.0, 32.0, n_samples)
    wind = rng.exponential(10, n_samples).clip(0, 45)
    wave = (wind * 0.07 + rng.normal(0.8, 0.4, n_samples)).clip(0.3, 5.0)
    chlorophyll = rng.lognormal(0.7, 0.8, n_samples).clip(0.1, 10.0)

    # Depth increases away from coast
    coast_lon = 76.0
    coast_dist = np.abs(lon - coast_lon) * 111 * np.cos(np.radians(lat))
    depth = (coast_dist * 2.5 + rng.normal(15, 12, n_samples)).clip(2, 300)

    month = rng.randint(1, 13, n_samples)
    hour = rng.randint(4, 20, n_samples)

    # ── Smooth, continuous label generation ────────────────────────────────
    # SST: Gaussian curve centered at 28.5°C (optimal for most Kerala species)
    sst_score = np.exp(-0.5 * ((sst - 28.5) / 1.5) ** 2)

    # Chlorophyll: logarithmic — higher is better up to a point (blooms are bad)
    chl_score = np.where(
        chlorophyll < 6.0,
        np.log1p(chlorophyll) / np.log1p(6.0),
        np.exp(-0.3 * (chlorophyll - 6.0))
    )

    # Wind: exponential decay — calm is best
    wind_score = np.exp(-0.04 * wind)

    # Wave: sigmoid penalty above 2m
    wave_score = 1.0 / (1.0 + np.exp(3.0 * (wave - 2.5)))

    # Depth: bell curve — continental shelf (30-120m) is prime fishing ground
    depth_score = np.exp(-0.5 * ((depth - 75) / 45) ** 2)

    # Distance: sigmoid — too close (< 5km) has less catch, too far (> 50km) is risky
    dist_score = 1.0 / (1.0 + np.exp(-0.3 * (coast_dist - 10))) * \
                 1.0 / (1.0 + np.exp(0.15 * (coast_dist - 50)))

    # Seasonal: Kerala fishing is best Oct-Mar (post-monsoon, pre-monsoon)
    season_score = 0.5 + 0.5 * np.cos((month - 12) * np.pi / 6)  # peaks Dec

    # Time of day: dawn/dusk are prime
    time_score = np.exp(-0.5 * ((hour - 6) / 3) ** 2) + \
                 0.5 * np.exp(-0.5 * ((hour - 17) / 2) ** 2)
    time_score = time_score / time_score.max()

    # Composite fish probability — weighted combination
    fish_prob = (
        0.25 * sst_score +
        0.20 * chl_score +
        0.15 * wind_score +
        0.10 * wave_score +
        0.12 * depth_score +
        0.08 * dist_score +
        0.05 * season_score +
        0.05 * time_score +
        rng.normal(0, 0.05, n_samples)  # Light noise
    )

    # Threshold: balanced classes (~40% positive for realistic class distribution)
    threshold = np.percentile(fish_prob, 60)
    fish_present = (fish_prob > threshold).astype(int)

    df = pd.DataFrame({
        "latitude": lat,
        "longitude": lon,
        "sst_celsius": np.round(sst, 1),
        "wind_speed_kmh": np.round(wind, 1),
        "wave_height_m": np.round(wave, 1),
        "chlorophyll_mg_m3": np.round(chlorophyll, 2),
        "depth_m": np.round(depth, 1),
        "distance_from_coast_km": np.round(coast_dist, 1),
        "month": month,
        "hour": hour,
        "fish_present": fish_present,
    })

    pos_rate = fish_present.mean()
    logger.info("[AI] Synthetic data: %d samples, %.1f%% positive class", n_samples, pos_rate * 100)
    return df


def _train_model(df: pd.DataFrame) -> xgb.XGBClassifier:
    """
    Train an XGBoost classifier on the provided DataFrame.
    Uses Scikit-Learn for train/test split and evaluation metrics.
    """
    X = df[FEATURE_COLUMNS]
    y = df["fish_present"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    model = xgb.XGBClassifier(
        n_estimators=200,
        max_depth=7,
        learning_rate=0.08,
        subsample=0.85,
        colsample_bytree=0.85,
        min_child_weight=3,
        gamma=0.1,
        reg_alpha=0.05,
        reg_lambda=1.0,
        eval_metric="logloss",
        random_state=42,
        use_label_encoder=False,
    )

    model.fit(
        X_train, y_train,
        eval_set=[(X_test, y_test)],
        verbose=False,
    )

    # Evaluate
    y_pred = model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred)
    logger.info("[AI] Model trained — Accuracy: %.3f, F1: %.3f", acc, f1)

    return model


def load_or_train_model() -> xgb.XGBClassifier:
    """
    Load a persisted XGBoost model from disk, or train a new one on synthetic data.
    """
    global _model, _model_version
    model_path = settings.MODEL_PATH

    if os.path.exists(model_path):
        with open(model_path, "rb") as f:
            _model = pickle.load(f)
        _model_version = _get_model_version_from_disk(model_path)
        logger.info("[AI] Loaded XGBoost model from disk.")
    else:
        logger.info("[AI] No saved model found — training on synthetic data...")
        df = _generate_synthetic_training_data()
        _model = _train_model(df)
        _model_version = "v1-synthetic"
        save_model(_model)
        logger.info("[AI] Model trained and saved to %s", model_path)

    return _model


def save_model(model: xgb.XGBClassifier):
    """Persist the model to disk."""
    model_path = settings.MODEL_PATH
    os.makedirs(os.path.dirname(model_path), exist_ok=True)
    with open(model_path, "wb") as f:
        pickle.dump(model, f)


def predict(features_df: pd.DataFrame) -> pd.DataFrame:
    """
    Run XGBoost prediction on a features DataFrame.
    Returns the DataFrame with added 'probability' and 'fish_present' columns.
    """
    global _model
    if _model is None:
        load_or_train_model()

    X = features_df[FEATURE_COLUMNS].copy()

    # Probability of fish presence
    probas = _model.predict_proba(X)[:, 1]
    predictions = _model.predict(X)

    features_df = features_df.copy()
    features_df["probability"] = probas
    features_df["fish_present"] = predictions

    return features_df


def get_model_version() -> str:
    """Return the current model version string."""
    return _model_version


def _get_model_version_from_disk(path: str) -> str:
    """Derive a version string from the model file's modification time."""
    import time
    mtime = os.path.getmtime(path)
    ts = time.strftime("%Y%m%d-%H%M", time.localtime(mtime))
    return f"v-{ts}"
