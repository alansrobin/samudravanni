print("Testing Antigravity Runner Import...")
try:
    from app.services.antigravity_runner import run_antigravity_loop
    print("Antigravity Runner Import: OK")
except Exception as e:
    print(f"Antigravity Runner Import: FAILED - {e}")

print("\nTesting ML Libraries...")
try:
    import pandas as pd
    import numpy as np
    import xgboost as xgb
    import sklearn
    print(f"Pandas: {pd.__version__}")
    print(f"NumPy: {np.__version__}")
    print(f"XGBoost: {xgb.__version__}")
    print(f"Scikit-Learn: {sklearn.__version__}")
    print("ML Libraries: OK")
except Exception as e:
    print(f"ML Libraries: FAILED - {e}")

print("\nTesting FastAPI app...")
try:
    from app.main import app
    print("FastAPI app: OK")
except Exception as e:
    print(f"FastAPI app: FAILED - {e}")
