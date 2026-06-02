import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from fastapi import APIRouter
from database import ds

router = APIRouter()

@router.get("/performance")
def get_performance(): return ds.get_analytics("supply_chain_analytics").get("supplier_performance", [])

@router.get("/kpis")
def get_kpis(): return ds.get_analytics("supply_chain_analytics").get("overall_kpis", {})

@router.get("/delay-distribution")
def get_delays(): return ds.get_analytics("supply_chain_analytics").get("delay_distribution", [])

@router.get("/transport-modes")
def get_transport(): return ds.get_analytics("supply_chain_analytics").get("transport_mode_analysis", [])
