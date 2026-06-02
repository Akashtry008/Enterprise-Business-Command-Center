import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from fastapi import APIRouter
from database import ds

router = APIRouter()

@router.get("/scores")
def get_scores(): return ds.get_analytics("risk_analytics").get("enterprise_risk_scores", [])

@router.get("/summary")
def get_summary(): return ds.get_analytics("risk_analytics").get("risk_summary", {})

@router.get("/classification-model")
def get_risk_model(): return ds.get_ml("risk_classification_results")
