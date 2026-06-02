import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from fastapi import APIRouter
from database import ds
import numpy as np

router = APIRouter()

def safe(v):
    if isinstance(v, (np.integer,)): return int(v)
    if isinstance(v, (np.floating,)): return float(round(v, 2))
    if isinstance(v, float): return round(v, 2)
    return v

@router.get("/kpis")
def get_executive_kpis():
    data = ds.get_analytics("executive_kpis")
    if data: return data
    sales = ds.get("fact_sales")
    hr    = ds.get("fact_hr")
    if sales.empty: return {"error": "Run ETL and Analytics first"}
    comp = sales[sales["Order_Status"]=="Completed"]
    rev  = float(comp["Revenue"].sum())
    cost = float(comp["Cost"].sum())
    pft  = rev - cost
    return {
        "total_revenue": round(rev,2), "total_cost": round(cost,2),
        "gross_profit": round(pft,2),
        "profit_margin_pct": round(pft/rev*100,2) if rev else 0,
        "total_transactions": int(len(comp)),
        "unique_customers": int(comp["Customer_ID"].nunique()),
        "avg_order_value": round(rev/len(comp),2) if len(comp) else 0,
        "attrition_rate_pct": round(float(hr["Attrition_Flag"].mean())*100,2) if not hr.empty and "Attrition_Flag" in hr.columns else 0,
    }

@router.get("/revenue-trend")
def get_revenue_trend():
    data = ds.get_analytics("sales_analytics")
    return data.get("revenue_by_year", [])

@router.get("/channel-split")
def get_channel_split():
    data = ds.get_analytics("sales_analytics")
    return data.get("channel_performance", [])
