"""
Zone generator — clusters high-probability prediction points into named fishing zones
with safety scoring and economic estimates.
"""

import json
import logging
import uuid
from typing import List, Dict, Any

import numpy as np
import pandas as pd

logger = logging.getLogger("samudravanni.zones")

# Kerala fishing zone name templates — assigned by latitude band (south to north)
ZONE_NAMES_ML = [
    "വിഴിഞ്ഞം തീരം", "കൊല്ലം ആഴക്കടൽ", "ആലപ്പുഴ മത്സ്യമേഖല",
    "കൊച്ചി തുറമുഖം", "തൃശ്ശൂർ തീരം", "കോഴിക്കോട് ആഴക്കടൽ",
    "കണ്ണൂർ മത്സ്യമേഖല", "കാസർഗോഡ് തീരം", "പൊന്നാനി കടൽ",
    "ബേപ്പൂർ തുറമുഖം", "തങ്കശ്ശേരി മേഖല", "മുനമ്പം തീരം",
]

# Expected catch rates by species (kg per trip) and market rates (INR/kg)
SPECIES_ECONOMICS = [
    {"species": "Sardine",   "rate_inr": 80,  "avg_catch_kg": 120},
    {"species": "Mackerel",  "rate_inr": 150, "avg_catch_kg": 60},
    {"species": "Tuna",      "rate_inr": 350, "avg_catch_kg": 25},
    {"species": "Seer Fish", "rate_inr": 500, "avg_catch_kg": 12},
    {"species": "Prawns",    "rate_inr": 600, "avg_catch_kg": 15},
    {"species": "Squid",     "rate_inr": 280, "avg_catch_kg": 20},
    {"species": "Pomfret",   "rate_inr": 450, "avg_catch_kg": 10},
    {"species": "Anchovy",   "rate_inr": 60,  "avg_catch_kg": 150},
]

AVG_FUEL_COST_PER_KM = 45  # INR per km for typical fishing boat


def _compute_safety(row: pd.Series) -> tuple:
    """
    Compute safety score (0-1) and label based on environmental conditions.

    Uses smooth sigmoid functions for realistic transitions instead of
    linear scaling that clusters everything near 0.5.
    """
    # Wind: sigmoid decay — rapid drop above 25 km/h
    wind = row.get("wind_speed_kmh", 10)
    wind_score = 1.0 / (1.0 + np.exp(0.2 * (wind - 25)))

    # Wave: sigmoid decay — rapid drop above 2.5m
    wave = row.get("wave_height_m", 1.0)
    wave_score = 1.0 / (1.0 + np.exp(3.0 * (wave - 2.5)))

    # Distance: sigmoid — very far is risky for small boats
    dist = row.get("distance_from_coast_km", 20)
    dist_score = 1.0 / (1.0 + np.exp(0.08 * (dist - 60)))

    safety = float(0.4 * wind_score + 0.4 * wave_score + 0.2 * dist_score)
    safety = round(min(1.0, max(0.0, safety)), 3)

    if safety >= 0.65:
        label = "safe"
    elif safety >= 0.35:
        label = "moderate"
    else:
        label = "dangerous"

    return safety, label


def _compute_economics(row: pd.Series, rng: np.random.RandomState) -> Dict[str, Any]:
    """
    Estimate economic outcomes for a fishing zone.
    Uses deterministic seeding based on zone position for consistent results.
    """
    prob = row.get("probability", 0.5)
    dist = row.get("distance_from_coast_km", 20)
    chl = row.get("chlorophyll_mg_m3", 2.0)

    # Pick dominant species based on depth/distance (deterministic)
    depth = row.get("depth_m", 50)
    if depth < 30:
        species_idx = rng.choice([0, 7])  # Sardine, Anchovy (nearshore)
    elif depth < 80:
        species_idx = rng.choice([1, 5, 6])  # Mackerel, Squid, Pomfret
    elif depth < 150:
        species_idx = rng.choice([2, 3, 4])  # Tuna, Seer Fish, Prawns
    else:
        species_idx = rng.choice([2, 3])  # Deep: Tuna, Seer Fish

    sp = SPECIES_ECONOMICS[species_idx]

    # Expected catch scales with probability and chlorophyll (nutrient proxy)
    nutrient_factor = min(2.0, np.log1p(chl) / np.log1p(3.0))
    expected_catch_kg = sp["avg_catch_kg"] * prob * nutrient_factor
    expected_revenue = round(expected_catch_kg * sp["rate_inr"], 0)

    # Fuel cost proportional to distance (round trip)
    fuel_cost = round(dist * 2 * AVG_FUEL_COST_PER_KM, 0)

    net_profit = round(expected_revenue - fuel_cost, 0)

    if net_profit > 5000:
        recommendation = "high"
    elif net_profit > 1000:
        recommendation = "medium"
    else:
        recommendation = "low"

    return {
        "expected_revenue_inr": expected_revenue,
        "fuel_cost_inr": fuel_cost,
        "net_profit_inr": net_profit,
        "economic_recommendation": recommendation,
    }


def generate_zones(df: pd.DataFrame, max_zones: int = 8) -> List[Dict[str, Any]]:
    """
    Generate fishing zones from prediction DataFrame:
      1. Run prediction if needed
      2. Filter to top high-probability clusters
      3. Cluster by latitude bands for geographic spread
      4. Add safety scoring and economic estimates
      5. Sort by probability descending

    Args:
        df: DataFrame with environmental features (prediction_engine.FEATURE_COLUMNS)
        max_zones: Maximum number of zones to generate

    Returns:
        List of zone dictionaries matching PredictionZone model fields
    """
    from app.ai.prediction_engine import predict, get_model_version

    # Run prediction if not already done
    if "probability" not in df.columns:
        df = predict(df)

    # Deterministic RNG seeded by data shape for reproducible economics
    rng = np.random.RandomState(len(df) + int(df["latitude"].sum() * 100) % 99991)

    # Only consider zones with meaningful probability
    candidates = df[df["probability"] > 0.55].copy()

    if len(candidates) < max_zones:
        logger.warning("[Zones] Only %d points above threshold, expanding to top %d.",
                       len(candidates), max_zones * 5)
        candidates = df.nlargest(max_zones * 5, "probability").copy()

    # Latitude-band clustering for geographic spread
    candidates = candidates.sort_values("latitude")
    n_points = len(candidates)
    chunk_size = max(1, n_points // max_zones)

    zones = []
    for i in range(0, min(n_points, max_zones * chunk_size), chunk_size):
        if len(zones) >= max_zones:
            break

        chunk = candidates.iloc[i:i + chunk_size]
        if len(chunk) == 0:
            continue

        # Use the single highest-probability point as zone center
        best_idx = chunk["probability"].idxmax()
        best_point = chunk.loc[best_idx]

        center_lat = round(float(best_point["latitude"]), 4)
        center_lon = round(float(best_point["longitude"]), 4)

        # Build zone polygon
        offset = 0.06  # ~6.6km radius
        coords = [
            [round(center_lat - offset, 4), round(center_lon - offset, 4)],
            [round(center_lat - offset, 4), round(center_lon + offset, 4)],
            [round(center_lat + offset, 4), round(center_lon + offset, 4)],
            [round(center_lat + offset, 4), round(center_lon - offset, 4)],
        ]

        # Average environmental conditions across chunk
        avg_row = chunk.mean(numeric_only=True)

        safety_score, safety_label = _compute_safety(avg_row)
        economics = _compute_economics(avg_row, rng)

        zone_name = ZONE_NAMES_ML[len(zones) % len(ZONE_NAMES_ML)]

        zone = {
            "zone_id": f"KL-{uuid.uuid4().hex[:8].upper()}",
            "name": zone_name,
            "coordinates": json.dumps(coords),
            "center_lat": center_lat,
            "center_lon": center_lon,
            "probability": round(float(avg_row.get("probability", 0.5)), 3),
            "safety_score": safety_score,
            "safety_label": safety_label,
            "sst_celsius": round(float(avg_row.get("sst_celsius", 28.0)), 1),
            "wind_speed_kmh": round(float(avg_row.get("wind_speed_kmh", 10.0)), 1),
            "wave_height_m": round(float(avg_row.get("wave_height_m", 1.0)), 1),
            **economics,
            "model_version": get_model_version(),
        }
        zones.append(zone)

    # Sort by probability descending — best zones first
    zones.sort(key=lambda z: z["probability"], reverse=True)

    logger.info("[Zones] Generated %d fishing zones.", len(zones))
    return zones
