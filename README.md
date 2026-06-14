# 🌊 SamudraVaani — സമുദ്രവാണി

> **AI-powered offline-first fishing zone predictor for Kerala fishermen**

[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/Frontend-React%20PWA-61DAFB)](https://react.dev/)
[![XGBoost](https://img.shields.io/badge/AI-XGBoost-EC6B2D)](https://xgboost.readthedocs.io/)
[![Offline](https://img.shields.io/badge/Mode-Offline--First-4CAF50)]()
[![License](https://img.shields.io/badge/License-MIT-blue)]()

---

## Overview

SamudraVaani ("Voice of the Ocean") is a production-grade Progressive Web App that predicts optimal fishing zones along the Kerala coast using machine learning. It is designed for artisanal fishermen who operate in areas with unreliable connectivity — the app works fully offline and syncs when internet is available.

### Key Capabilities

| Feature | Description |
|---------|-------------|
| 🤖 **AI Predictions** | XGBoost model trained on oceanographic features (SST, chlorophyll, wind, waves, bathymetry) to predict fish presence probability |
| 🗺️ **Interactive Map** | Leaflet-based map with color-coded zone polygons (safe/moderate/dangerous) |
| 📱 **Offline-First PWA** | IndexedDB caching + Service Worker — works without internet |
| 🔄 **Auto-Sync** | Queued catch logs sync automatically when connectivity returns |
| 🇮🇳 **Malayalam UI** | Full i18n support — toggle between മലയാളം and English |
| 💰 **Economics** | Revenue/fuel cost/net profit estimates per zone based on species and distance |
| 🔁 **Auto-Retrain** | Drift detection triggers model retraining from real catch data |

---

## Architecture

```
┌─────────────────────────────────────────────────┐
│  React PWA (Offline-First)                      │
│  ├── Leaflet Map + Zone Overlays                │
│  ├── IndexedDB (idb) — cached zones + catch Q   │
│  ├── i18n (Malayalam / English)                  │
│  └── Service Worker (Workbox)                    │
└────────────────────┬────────────────────────────┘
                     │ /api/*
┌────────────────────▼────────────────────────────┐
│  FastAPI Backend (Async Python)                  │
│  ├── Auth Router    — JWT login/register         │
│  ├── Prediction API — serve active zones         │
│  ├── Catch Log API  — deduplicated logging       │
│  ├── Sync API       — batch offline push         │
│  ├── XGBoost Engine — predict fish probability   │
│  ├── Data Pipeline  — Kerala coast grid + env    │
│  ├── Zone Generator — clustering + safety + econ │
│  └── APScheduler   — pipeline every 6 hours      │
│           │                                      │
│  SQLite (dev) / PostgreSQL (prod)                │
└──────────────────────────────────────────────────┘
```

---

## Quick Start

### Prerequisites

- **Python** ≥ 3.11
- **Node.js** ≥ 20
- **npm** ≥ 10

### 1. Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Linux/macOS (bash/zsh)
source .venv/bin/activate.fish   # Linux/macOS (fish)
# .venv\Scripts\activate         # Windows
pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8001
```

The first startup auto-creates the database, trains an initial XGBoost model on synthetic data, and generates 8 prediction zones.

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173** — the Vite dev server proxies API calls to the backend on port 8001.

---

## Project Structure

```
samudravanni/
├── backend/                  # FastAPI + XGBoost Backend
│   ├── app/
│   │   ├── ai/               # ML prediction engine, data pipeline, zone generator
│   │   ├── models/            # SQLAlchemy ORM models
│   │   ├── routers/           # API route handlers
│   │   ├── services/          # Auth, retraining, Antigravity runner
│   │   ├── config.py          # Pydantic settings
│   │   ├── database.py        # Async SQLAlchemy engine
│   │   └── main.py            # FastAPI app entry point
│   ├── scheduler.py           # APScheduler prediction pipeline
│   ├── run_pipeline_once.py   # One-shot pipeline runner
│   ├── requirements.txt
│   └── README.md
│
├── frontend/                 # React PWA Frontend
│   ├── src/
│   │   ├── components/        # Navbar, ZoneCard, OfflineBanner, LoadingSpinner
│   │   ├── pages/             # Dashboard, CatchLog, Login, Register, Settings
│   │   ├── services/          # API client, auth service
│   │   ├── db/                # IndexedDB offline storage
│   │   ├── i18n/              # Malayalam + English translations
│   │   ├── App.jsx            # Root router + offline detection
│   │   ├── main.jsx           # Entry point
│   │   └── index.css          # Global styles + glassmorphism
│   ├── vite.config.js         # Vite + PWA + proxy config
│   ├── tailwind.config.js     # Ocean-themed design tokens
│   └── README.md
│
├── .antigravity/              # Antigravity CLI state
└── README.md                  # ← You are here
```

---

## ML Stack

| Library | Version | Role |
|---------|---------|------|
| **XGBoost** | 3.2.0 | Gradient-boosted decision trees for fish presence classification |
| **Pandas** | 3.0.3 | DataFrame-based feature engineering and data pipeline |
| **Scikit-Learn** | 1.9.0 | Train/test splitting, accuracy/F1 evaluation |
| **NumPy** | 2.4.6 | Numerical computation for synthetic data generation |

### Prediction Features

The model uses 10 oceanographic and temporal features:

| Feature | Range | Significance |
|---------|-------|-------------|
| `sst_celsius` | 25–32°C | Sea Surface Temperature — optimal fish activity at 27.5–29.5°C |
| `chlorophyll_mg_m3` | 0.1–10 mg/m³ | Proxy for nutrient richness and primary productivity |
| `wind_speed_kmh` | 0–45 km/h | Affects sea state and fishing safety |
| `wave_height_m` | 0.3–5.0 m | Correlated with wind; safety constraint |
| `depth_m` | 2–300 m | Continental shelf (30–120m) is prime fishing ground |
| `distance_from_coast_km` | 0.5–80 km | Artisanal boats optimal at 8–35 km offshore |
| `latitude` / `longitude` | Kerala bbox | Spatial position along the coast |
| `month` | 1–12 | Seasonal patterns (best Oct–Mar post-monsoon) |
| `hour` | 4–20 | Diurnal patterns (dawn/dusk peaks) |

---

## Environment Variables

Create a `.env` file in the `backend/` directory:

```env
SECRET_KEY=your-jwt-secret-key-change-this
DATABASE_URL=sqlite+aiosqlite:///./samudravanni.db
MODEL_PATH=app/ai/xgb_model.pkl
PIPELINE_INTERVAL_HOURS=6
```

---

## License

MIT — see [LICENSE](LICENSE) for details.
