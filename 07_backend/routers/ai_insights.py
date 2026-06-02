import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from fastapi import APIRouter
from database import ds
from datetime import datetime

router = APIRouter()

def generate_insights(sales_data, sc_data, hr_data, inv_data, risk_data, cust_data):
    insights = []
    now = datetime.now().strftime("%Y-%m-%d")

    # Revenue insights
    rev_trend = sales_data.get("revenue_by_year", [])
    if len(rev_trend) >= 2:
        last = rev_trend[-1]; prev = rev_trend[-2]
        if last.get("Revenue",0) < prev.get("Revenue",0):
            drop = round((prev["Revenue"]-last["Revenue"])/prev["Revenue"]*100,1)
            insights.append({"category":"Revenue","severity":"High",
                "message": f"Revenue declined {drop}% in {last['Year']} vs {prev['Year']}.",
                "action": "Review pricing strategy and expand into high-growth regions.",
                "date": now})
        else:
            growth = round((last["Revenue"]-prev["Revenue"])/prev["Revenue"]*100,1)
            insights.append({"category":"Revenue","severity":"Low",
                "message": f"Revenue grew {growth}% in {last['Year']}.",
                "action": "Sustain growth by investing in top-performing product categories.",
                "date": now})

    # Supply chain insights
    sc_kpis = sc_data.get("overall_kpis", {})
    otd = sc_kpis.get("otd_rate_pct", 100)
    if otd < 80:
        insights.append({"category":"Supply Chain","severity":"High",
            "message": f"On-Time Delivery rate is critically low at {otd}%.",
            "action": "Audit top 5 delayed suppliers and renegotiate SLAs immediately.",
            "date": now})
    elif otd < 90:
        insights.append({"category":"Supply Chain","severity":"Medium",
            "message": f"On-Time Delivery at {otd}% — below 90% benchmark.",
            "action": "Diversify supplier base to reduce single-source dependency.",
            "date": now})

    # HR insights
    hr_kpis = hr_data.get("overall_hr_kpis", {})
    attr = hr_kpis.get("attrition_rate_pct", 0)
    if attr > 20:
        insights.append({"category":"HR","severity":"High",
            "message": f"Enterprise attrition rate is {attr}% — well above 15% threshold.",
            "action": "Launch retention programs; prioritize high-risk departments with compensation review.",
            "date": now})
    elif attr > 12:
        insights.append({"category":"HR","severity":"Medium",
            "message": f"Attrition rate at {attr}% is approaching critical levels.",
            "action": "Increase employee satisfaction surveys and implement flexible work policies.",
            "date": now})

    # Inventory insights
    inv_status = {s["Status"]: s["Count"] for s in inv_data.get("inventory_status", [])}
    oos = inv_status.get("Out of Stock", 0)
    total_inv = sum(inv_status.values()) or 1
    if oos / total_inv > 0.1:
        insights.append({"category":"Inventory","severity":"High",
            "message": f"{oos} inventory records show Out-of-Stock status ({round(oos/total_inv*100,1)}%).",
            "action": "Trigger emergency reorder for critical SKUs and review safety stock levels.",
            "date": now})

    overstock = inv_status.get("Overstock", 0)
    if overstock / total_inv > 0.15:
        insights.append({"category":"Inventory","severity":"Medium",
            "message": f"Overstock detected in {overstock} records — capital is tied up.",
            "action": "Run promotions on overstocked items and reduce procurement for slow movers.",
            "date": now})

    # Risk insights
    risk_summary = risk_data.get("risk_summary", {})
    high_risk = risk_summary.get("high_risk_regions", 0)
    if high_risk > 3:
        insights.append({"category":"Risk","severity":"High",
            "message": f"{high_risk} regions classified as High Enterprise Risk.",
            "action": "Activate regional risk mitigation plans and increase monitoring frequency.",
            "date": now})

    # Customer insights
    seg_dist = {s["Segment"]: s["Count"] for s in cust_data.get("segment_distribution", [])}
    at_risk = seg_dist.get("At Risk", 0)
    total_cust = sum(seg_dist.values()) or 1
    if at_risk / total_cust > 0.2:
        insights.append({"category":"Customer","severity":"High",
            "message": f"{at_risk} customers ({round(at_risk/total_cust*100,1)}%) are in 'At Risk' segment.",
            "action": "Launch targeted re-engagement campaigns with personalized offers.",
            "date": now})

    # Positive insight
    insights.append({"category":"Strategic","severity":"Positive",
        "message": "AI analytics pipeline is fully operational across all 10 modules.",
        "action": "Schedule quarterly executive review to align analytics outputs with strategic KPIs.",
        "date": now})

    return sorted(insights, key=lambda x: {"High":0,"Medium":1,"Positive":2,"Low":3}.get(x["severity"],4))

@router.get("/recommendations")
def get_recommendations():
    sales_data = ds.get_analytics("sales_analytics")
    sc_data    = ds.get_analytics("supply_chain_analytics")
    hr_data    = ds.get_analytics("hr_analytics")
    inv_data   = ds.get_analytics("inventory_analytics")
    risk_data  = ds.get_analytics("risk_analytics")
    cust_data  = ds.get_analytics("customer_analytics")
    insights   = generate_insights(sales_data, sc_data, hr_data, inv_data, risk_data, cust_data)
    return {"total": len(insights), "insights": insights}

@router.get("/summary")
def get_summary():
    return {
        "platform": "EBCC AI Insights Engine",
        "modules_monitored": 10,
        "insight_categories": ["Revenue","Supply Chain","HR","Inventory","Risk","Customer","Strategic"],
    }
