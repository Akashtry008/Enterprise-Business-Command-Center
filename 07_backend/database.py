"""
EBCC - FastAPI: Data Service Layer
Loads clean CSVs and serves them to all routers.
Optionally connects to MySQL via .env
"""
import os, json
import pandas as pd

CLEAN_DIR  = r"d:\EBCC - Data Analysis\03_etl\clean_data"
ANALYTICS  = r"d:\EBCC - Data Analysis\09_outputs\analytics"
ML_RESULTS = r"d:\EBCC - Data Analysis\09_outputs\ml_results"

# ── CSV LOADERS ──────────────────────────────────────────────
def load_csv(name: str) -> pd.DataFrame:
    path = os.path.join(CLEAN_DIR, f"{name}_clean.csv")
    if os.path.exists(path):
        return pd.read_csv(path)
    return pd.DataFrame()

def load_analytics(name: str) -> dict:
    path = os.path.join(ANALYTICS, f"{name}.json")
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return {}

def load_ml(name: str) -> dict:
    path = os.path.join(ML_RESULTS, f"{name}.json")
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return {}

# ── CACHED DATAFRAMES ────────────────────────────────────────
class DataStore:
    _cache = {}

    @classmethod
    def get(cls, name: str) -> pd.DataFrame:
        if name not in cls._cache:
            cls._cache[name] = load_csv(name)
        return cls._cache[name]

    @classmethod
    def get_analytics(cls, name: str) -> dict:
        key = f"analytics_{name}"
        if key not in cls._cache:
            cls._cache[key] = load_analytics(name)
        return cls._cache[key]

    @classmethod
    def get_ml(cls, name: str) -> dict:
        key = f"ml_{name}"
        if key not in cls._cache:
            cls._cache[key] = load_ml(name)
        return cls._cache[key]

ds = DataStore()
