import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from fastapi import APIRouter
from database import ds

router = APIRouter()

@router.get("/all-models")
def get_all_models():
    return {
        "revenue_forecasting":       ds.get_ml("revenue_forecasting_results"),
        "profit_prediction":         ds.get_ml("profit_prediction_results"),
        "demand_forecasting":        ds.get_ml("demand_forecasting_results"),
        "attrition_prediction":      ds.get_ml("attrition_prediction_results"),
        "customer_segmentation":     ds.get_ml("customer_segmentation_results"),
        "risk_classification":       ds.get_ml("risk_classification_results"),
    }

@router.get("/revenue")
def get_rev(): return ds.get_ml("revenue_forecasting_results")

@router.get("/demand")
def get_demand(): return ds.get_ml("demand_forecasting_results")

@router.get("/profit")
def get_profit(): return ds.get_ml("profit_prediction_results")

@router.get("/attrition")
def get_attrition(): return ds.get_ml("attrition_prediction_results")

@router.get("/segmentation")
def get_seg(): return ds.get_ml("customer_segmentation_results")

@router.get("/risk")
def get_risk(): return ds.get_ml("risk_classification_results")
