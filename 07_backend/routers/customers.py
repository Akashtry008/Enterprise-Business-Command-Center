import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from fastapi import APIRouter
from database import ds

router = APIRouter()

@router.get("/segments")
def get_segments(): return ds.get_analytics("customer_analytics").get("segment_distribution", [])

@router.get("/clv")
def get_clv(): return ds.get_analytics("customer_analytics").get("clv_by_segment", [])

@router.get("/top")
def get_top(): return ds.get_analytics("customer_analytics").get("top_20_customers", [])

@router.get("/rfm")
def get_rfm(): return ds.get_analytics("customer_analytics").get("rfm_segment_summary", [])

@router.get("/growth")
def get_growth(): return ds.get_analytics("customer_analytics").get("customer_growth", [])

@router.get("/by-industry")
def get_industry(): return ds.get_analytics("customer_analytics").get("revenue_by_industry", [])

@router.get("/retention")
def get_retention(): return ds.get_analytics("customer_analytics").get("retention_rates", {})

@router.get("/segmentation-model")
def get_seg_model(): return ds.get_ml("customer_segmentation_results")
