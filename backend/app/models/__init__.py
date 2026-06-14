# Import all models so Base.metadata sees them
from app.models.fisherman import Fisherman
from app.models.catch_log import CatchLog
from app.models.prediction_zone import PredictionZone
from app.models.sync_queue import SyncQueueItem

__all__ = ["Fisherman", "CatchLog", "PredictionZone", "SyncQueueItem"]
