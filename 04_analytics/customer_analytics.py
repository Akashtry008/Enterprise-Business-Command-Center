"""
EBCC - Module 3: Customer Analytics
RFM, CLV, segmentation, retention, and growth analysis.
"""
import pandas as pd
import numpy as np
import json, os

OUT = r"d:\EBCC - Data Analysis\09_outputs\analytics"
os.makedirs(OUT, exist_ok=True)

def load_clean(name):
    p = rf"d:\EBCC - Data Analysis\03_etl\clean_data\{name}_clean.csv"
    return pd.read_csv(p) if os.path.exists(p) else pd.DataFrame()

def run_customer_analytics():
    print("="*55); print(" MODULE 3 — CUSTOMER ANALYTICS"); print("="*55)
    sales = load_clean("fact_sales")
    cust  = load_clean("dim_customer")
    dates = load_clean("dim_date")
    results = {}

    if sales.empty or cust.empty:
        print("  ❌ Missing data."); return {}

    comp = sales[sales["Order_Status"]=="Completed"].copy()

    if not dates.empty:
        comp = comp.merge(dates[["Date_ID","Full_Date","Year","Month"]], on="Date_ID", how="left")
        comp["Full_Date"] = pd.to_datetime(comp["Full_Date"])

    # ── Segment Distribution ─────────────────────────────────
    if "Segment" in cust.columns:
        seg = cust["Segment"].value_counts().reset_index()
        seg.columns = ["Segment","Count"]
        seg["Pct"] = (seg["Count"]/seg["Count"].sum()*100).round(2)
        results["segment_distribution"] = seg.to_dict("records")
        print(f"  Segments: {seg['Segment'].tolist()}")

    # ── CLV by Segment ───────────────────────────────────────
    if "CLV" in cust.columns and "Segment" in cust.columns:
        clv = cust.groupby("Segment").agg(
            Customers=("Customer_ID","count"),
            Avg_CLV=("CLV","mean"), Total_CLV=("CLV","sum"),
            Min_CLV=("CLV","min"), Max_CLV=("CLV","max")
        ).round(2).reset_index()
        results["clv_by_segment"] = clv.to_dict("records")

    # ── Revenue per Customer ─────────────────────────────────
    cust_rev = comp.groupby("Customer_ID").agg(
        Total_Revenue=("Revenue","sum"),
        Total_Orders=("Sales_ID","count"),
        Avg_Order_Value=("Revenue","mean"),
        Total_Profit=("Profit","sum") if "Profit" in comp.columns else ("Revenue","mean")
    ).round(2).reset_index()
    merged = cust_rev.merge(cust[["Customer_ID","Customer_Name","Segment","Country","Industry"]], on="Customer_ID", how="left")

    # ── Top 20 Customers ─────────────────────────────────────
    top20 = merged.nlargest(20,"Total_Revenue")[
        ["Customer_ID","Customer_Name","Segment","Country","Total_Revenue","Total_Orders"]
    ]
    results["top_20_customers"] = top20.to_dict("records")
    print(f"  Top 20 customers computed")

    # ── RFM Summary (if RFM computed by transformer) ─────────
    rfm_cols = [c for c in cust.columns if c in ["Recency","Frequency","Monetary","RFM_Total","RFM_Segment"]]
    if rfm_cols:
        rfm_seg = cust.groupby("RFM_Segment").agg(
            Count=("Customer_ID","count"),
            Avg_Recency=("Recency","mean"),
            Avg_Frequency=("Frequency","mean"),
            Avg_Monetary=("Monetary","mean"),
        ).round(2).reset_index()
        results["rfm_segment_summary"] = rfm_seg.to_dict("records")

    # ── Customer Growth by Year ──────────────────────────────
    if "Registration_Date" in cust.columns:
        cust["Reg_Year"] = pd.to_datetime(cust["Registration_Date"], errors="coerce").dt.year
        growth = cust.groupby("Reg_Year")["Customer_ID"].count().reset_index()
        growth.columns = ["Year","New_Customers"]
        growth["Cumulative"] = growth["New_Customers"].cumsum()
        results["customer_growth"] = growth.dropna().to_dict("records")

    # ── Revenue by Industry ──────────────────────────────────
    if "Industry" in cust.columns:
        ind_rev = merged.groupby("Industry").agg(
            Revenue=("Total_Revenue","sum"), Customers=("Customer_ID","count")
        ).round(2).reset_index().sort_values("Revenue", ascending=False)
        results["revenue_by_industry"] = ind_rev.to_dict("records")

    # ── Retention Rate (multi-year buyers) ───────────────────
    if "Year" in comp.columns:
        cust_per_year = comp.groupby(["Customer_ID","Year"]).size().reset_index(name="Orders")
        pivot = cust_per_year.pivot_table(index="Customer_ID", columns="Year", values="Orders", aggfunc="sum").fillna(0)
        years = sorted(pivot.columns.tolist())
        retention = {}
        for i in range(1, len(years)):
            base  = set(pivot[pivot[years[i-1]]>0].index)
            ret   = set(pivot[(pivot[years[i-1]]>0)&(pivot[years[i]]>0)].index)
            retention[f"{years[i-1]}_to_{years[i]}"] = round(len(ret)/len(base)*100,2) if base else 0
        results["retention_rates"] = retention

    with open(f"{OUT}/customer_analytics.json","w") as f:
        json.dump(results, f, indent=2, default=str)
    print(f"\n  ✅ Saved: customer_analytics.json")
    return results

if __name__ == "__main__":
    run_customer_analytics()
