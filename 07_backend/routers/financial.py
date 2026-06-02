import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from fastapi import APIRouter
from database import ds

router = APIRouter()

@router.get("/pnl")
def get_pnl(): return ds.get_analytics("financial_analytics").get("pnl_by_year", [])

@router.get("/budget-vs-actual")
def get_budget(): return ds.get_analytics("financial_analytics").get("budget_vs_actual", [])

@router.get("/by-category")
def get_by_cat(): return ds.get_analytics("financial_analytics").get("profitability_by_category", [])

@router.get("/profit-forecast")
def get_profit_forecast(): return ds.get_ml("profit_prediction_results")
