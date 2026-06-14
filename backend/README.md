# 🐍 SamudraVaani Backend

> Async FastAPI backend with XGBoost AI prediction engine

---

## Tech Stack

| Component | Technology |
|-----------|-----------|
| **Framework** | FastAPI (async) |
| **Database** | SQLite via aiosqlite (dev) / PostgreSQL (prod) |
| **ORM** | SQLAlchemy 2.0 (async) |
| **ML Engine** | XGBoost + Pandas + Scikit-Learn |
| **Auth** | JWT (python-jose) + passlib (bcrypt) |
| **Scheduler** | APScheduler (6-hour prediction pipeline) |
| **Python** | ≥ 3.11 |

---

## Setup

```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate        # Linux/macOS (bash/zsh)
source .venv/bin/activate.fish   # Linux/macOS (fish)
# .venv\Scripts\activate         # Windows

# Install dependencies
pip install -r requirements.txt

# Run the server
uvicorn app.main:app --host 127.0.0.1 --port 8001
```

On first startup, the app will:
1. Create all database tables in `samudravanni.db`
2. Train an XGBoost model on synthetic oceanographic data
3. Generate 8 prediction zones along the Kerala coast
4. Schedule automatic re-prediction every 6 hours

---

## Project Structure

```
backend/
├── app/
│   ├── ai/
│   │   ├── prediction_engine.py   # XGBoost model: load, train, predict
│   │   ├── data_pipeline.py       # Kerala coast grid + environmental features
│   │   └── zone_generator.py      # Clustering, safety scoring, economics
│   ├── models/
│   │   ├── fisherman.py           # User model (auth + profile)
│   │   ├── catch_log.py           # Catch logging with offline dedup
│   │   ├── prediction_zone.py     # AI-generated zone data
│   │   └── sync_queue.py          # Offline sync queue
│   ├── routers/
│   │   ├── auth.py                # POST /api/auth/register, /login, GET /me
│   │   ├── predictions.py         # GET /api/prediction/zones
│   │   ├── catch_logs.py          # POST /api/catch, GET /api/catch
│   │   └── sync.py                # POST /api/sync/push, GET /api/sync/status
│   ├── services/
│   │   ├── auth_service.py        # JWT token creation + password hashing
│   │   ├── retraining_service.py  # Drift detection + auto-retrain
│   │   └── antigravity_runner.py  # Async subprocess for Antigravity CLI
│   ├── config.py                  # Pydantic Settings (env vars)
│   ├── database.py                # Async SQLAlchemy engine + session
│   └── main.py                    # FastAPI app with lifespan
├── scheduler.py                   # APScheduler pipeline runner
├── run_pipeline_once.py           # One-shot pipeline (manual/testing)
├── test_debug.py                  # Import verification script
├── requirements.txt
└── .env                           # Environment variables
```

---

## API Endpoints

### Authentication

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/auth/register` | Create new fisherman account |
| `POST` | `/api/auth/login` | Login (returns JWT) |
| `GET` | `/api/auth/me` | Get current user profile |

### Predictions

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/prediction/zones` | List all active prediction zones |
| `POST` | `/api/prediction/run` | Manually trigger prediction pipeline |

### Catch Logging

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/catch` | Log a new catch (lat, lon, species, weight) |
| `GET` | `/api/catch` | Get catch history for current user |

### Offline Sync

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/sync/push` | Batch push queued offline actions |
| `GET` | `/api/sync/status` | Health check + sync stats |

---

## AI Pipeline

### Training Data Generation

The synthetic data generator produces 8,000 samples using smooth, continuous functions calibrated to Kerala coast oceanography:

- **SST**: Gaussian bell curve centered at 28.5°C (optimal for sardine/mackerel)
- **Chlorophyll**: Log-normal distribution with bloom penalty above 6 mg/m³
- **Wind**: Exponential decay — catch probability drops sharply above 15 km/h
- **Waves**: Sigmoid penalty — rapid quality drop above 2.5m
- **Depth**: Gaussian targeting continental shelf (30–120m)
- **Season**: Cosine wave peaking in December (post-monsoon)
- **Time**: Dual Gaussian peaks at dawn (6 AM) and dusk (5 PM)

### Auto-Retraining

The `retraining_service.py` monitors:
- **Catch log volume**: triggers retrain when sufficient new catch data accumulates
- **Model age**: forces retrain after configurable hours
- **Prediction drift**: detects distribution shifts in incoming data

---

## Environment Variables

```env
SECRET_KEY=your-jwt-secret           # JWT signing key
DATABASE_URL=sqlite+aiosqlite:///./samudravanni.db
MODEL_PATH=app/ai/xgb_model.pkl     # XGBoost model file path
PIPELINE_INTERVAL_HOURS=6            # Re-prediction frequency
```
