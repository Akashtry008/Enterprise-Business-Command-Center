import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from fastapi import APIRouter, Query
from database import ds
from typing import Optional

router = APIRouter()

@router.get("/revenue")
def get_revenue(year: Optional[int] = None):
    data = ds.get_analytics("sales_analytics")
    rows = data.get("revenue_by_year", [])
    if year: rows = [r for r in rows if r.get("Year") == year]
    return rows

@router.get("/by-month")
def get_monthly(): return ds.get_analytics("sales_analytics").get("revenue_by_month", [])

@router.get("/by-quarter")
def get_quarterly(): return ds.get_analytics("sales_analytics").get("revenue_by_quarter", [])

@router.get("/top-products")
def get_top_products(): return ds.get_analytics("sales_analytics").get("top_10_products", [])

@router.get("/by-category")
def get_by_category(): return ds.get_analytics("sales_analytics").get("category_performance", [])

@router.get("/by-region")
def get_by_region(): return ds.get_analytics("sales_analytics").get("regional_performance", [])

@router.get("/by-country")
def get_by_country(): return ds.get_analytics("sales_analytics").get("top_20_countries", [])

@router.get("/channel")
def get_channel(): return ds.get_analytics("sales_analytics").get("channel_performance", [])

@router.get("/forecast")
def get_forecast(): return ds.get_ml("revenue_forecasting_results")
