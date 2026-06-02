import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from fastapi import APIRouter
from database import ds

router = APIRouter()

@router.get("/status")
def get_status(): return ds.get_analytics("inventory_analytics").get("inventory_status", [])

@router.get("/by-category")
def get_by_cat(): return ds.get_analytics("inventory_analytics").get("inventory_by_category", [])

@router.get("/top-turnover")
def get_turnover(): return ds.get_analytics("inventory_analytics").get("top_10_by_turnover", [])

@router.get("/warehouse-utilization")
def get_warehouses(): return ds.get_analytics("inventory_analytics").get("warehouse_utilization", [])

@router.get("/demand-forecast")
def get_demand(): return ds.get_ml("demand_forecasting_results")

@router.get("/reorder-suggestions")
def get_reorder():
    import pandas as pd
    path = r"d:\EBCC - Data Analysis\09_outputs\ml_results\reorder_suggestions.csv"
    if os.path.exists(path):
        return pd.read_csv(path).head(50).to_dict("records")
    return []
