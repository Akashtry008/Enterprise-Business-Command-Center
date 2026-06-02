import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from fastapi import APIRouter
from database import ds

router = APIRouter()

@router.get("/kpis")
def get_kpis(): return ds.get_analytics("hr_analytics").get("overall_hr_kpis", {})

@router.get("/attrition-by-dept")
def get_attrition(): return ds.get_analytics("hr_analytics").get("attrition_by_department", [])

@router.get("/by-gender")
def get_gender(): return ds.get_analytics("hr_analytics").get("metrics_by_gender", [])

@router.get("/performance-distribution")
def get_performance(): return ds.get_analytics("hr_analytics").get("performance_distribution", [])

@router.get("/attrition-model")
def get_attrition_model(): return ds.get_ml("attrition_prediction_results")
