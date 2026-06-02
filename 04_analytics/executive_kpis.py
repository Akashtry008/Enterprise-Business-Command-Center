"""
EBCC - Module 1: Executive KPIs Analytics
Generates top-level KPIs for the C-Suite dashboard.
"""
import pandas as pd
import numpy as np
import json, os

OUT = r"d:\EBCC - Data Analysis\09_outputs\analytics"
os.makedirs(OUT, exist_ok=True)

def load_clean(name):
    path = rf"d:\EBCC - Data Analysis\03_etl\clean_data\{name}_clean.csv"
    return pd.read_csv(path) if os.path.exists(path) else pd.DataFrame()

def run_executive_kpis():
    print("=" * 55)
    print(" MODULE 1 — EXECUTIVE KPIs")
    print("=" * 55)

    sales = load_clean("fact_sales")
    hr    = load_clean("fact_hr")
    inv   = load_clean("fact_inventory")
    dates = load_clean("dim_date")

    completed = sales[sales["Order_Status"] == "Completed"].copy() if not sales.empty else pd.DataFrame()

    if not completed.empty:
        total_rev  = completed["Revenue"].sum()
        total_cost = completed["Cost"].sum()
        gross_pft  = completed["Profit"].sum() if "Profit" in completed.columns else total_rev - total_cost
        net_margin = round(gross_pft / total_rev * 100, 2) if total_rev else 0
        txn_count  = len(completed)
        unique_cust= completed["Customer_ID"].nunique()
        avg_order  = round(total_rev / txn_count, 2) if txn_count else 0

        # YoY revenue growth
        if not dates.empty:
            sales_d = completed.merge(dates[["Date_ID","Year"]], on="Date_ID")
            yr_rev = sales_d.groupby("Year")["Revenue"].sum().sort_index()
            yoy = yr_rev.pct_change().iloc[-1] * 100 if len(yr_rev) > 1 else 0
        else:
            yoy = 0

        # Channel split
        channel_rev = completed.groupby("Sales_Channel")["Revenue"].sum().to_dict()

        # Top region
        top_region = completed.groupby("Region_ID")["Revenue"].sum().idxmax() if "Region_ID" in completed.columns else "N/A"

        kpis = {
            "total_revenue":         round(total_rev, 2),
            "total_cost":            round(total_cost, 2),
            "gross_profit":          round(gross_pft, 2),
            "net_profit_margin_pct": net_margin,
            "revenue_yoy_growth_pct":round(yoy, 2),
            "total_transactions":    txn_count,
            "unique_customers":      int(unique_cust),
            "avg_order_value":       avg_order,
            "channel_revenue":       {k: round(v,2) for k,v in channel_rev.items()},
            "top_region_id":         int(top_region) if isinstance(top_region, (int, np.integer)) else str(top_region),
        }
    else:
        kpis = {"error": "No completed sales data found."}

    # HR KPIs
    if not hr.empty:
        attrition_rate = round(hr["Attrition_Flag"].mean() * 100, 2) if "Attrition_Flag" in hr.columns else 0
        avg_perf       = round(hr["Performance_Score"].mean(), 2) if "Performance_Score" in hr.columns else 0
        avg_salary     = round(hr["Base_Salary"].mean(), 2) if "Base_Salary" in hr.columns else 0
        kpis.update({
            "attrition_rate_pct": attrition_rate,
            "avg_performance_score": avg_perf,
            "avg_base_salary": avg_salary,
        })

    # Inventory KPIs
    if not inv.empty and "Inventory_Status" in inv.columns:
        inv_summary = inv["Inventory_Status"].value_counts().to_dict()
        kpis["inventory_status_summary"] = inv_summary

    # Print
    for k, v in kpis.items():
        if not isinstance(v, dict):
            print(f"  {k:<35} {v}")

    # Save
    with open(f"{OUT}/executive_kpis.json", "w") as f:
        json.dump(kpis, f, indent=2)
    print(f"\n  ✅ Saved: executive_kpis.json")
    return kpis

if __name__ == "__main__":
    run_executive_kpis()
