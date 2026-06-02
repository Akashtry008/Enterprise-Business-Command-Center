"""
EBCC - Module 2: Sales Analytics
Revenue, product, category, country, and regional performance analysis.
"""
import pandas as pd
import numpy as np
import json, os

OUT = r"d:\EBCC - Data Analysis\09_outputs\analytics"
os.makedirs(OUT, exist_ok=True)

def load_clean(name):
    path = rf"d:\EBCC - Data Analysis\03_etl\clean_data\{name}_clean.csv"
    return pd.read_csv(path) if os.path.exists(path) else pd.DataFrame()

def run_sales_analytics():
    print("=" * 55)
    print(" MODULE 2 — SALES ANALYTICS")
    print("=" * 55)

    sales   = load_clean("fact_sales")
    dates   = load_clean("dim_date")
    prod    = load_clean("dim_product")
    region  = load_clean("dim_region")
    results = {}

    if sales.empty:
        print("  ❌ No sales data."); return {}

    comp = sales[sales["Order_Status"] == "Completed"].copy()

    # Merge dimensions
    if not dates.empty:
        comp = comp.merge(dates[["Date_ID","Year","Quarter","Month","Month_Name"]], on="Date_ID", how="left")
    if not prod.empty:
        comp = comp.merge(prod[["Product_ID","Product_Name","Category","Sub_Category"]], on="Product_ID", how="left")
    if not region.empty:
        comp = comp.merge(region[["Region_ID","Region_Name","Country","Continent"]], on="Region_ID", how="left")

    # ── Revenue by Year ──────────────────────────────────────
    if "Year" in comp.columns:
        yr = comp.groupby("Year").agg(
            Revenue=("Revenue","sum"), Cost=("Cost","sum"),
            Profit=("Profit","sum"), Orders=("Sales_ID","count")
        ).round(2).reset_index()
        yr["Profit_Margin_Pct"] = (yr["Profit"]/yr["Revenue"]*100).round(2)
        results["revenue_by_year"] = yr.to_dict("records")
        print(f"  Revenue by Year: {len(yr)} rows")

    # ── Revenue by Quarter ───────────────────────────────────
    if "Year" in comp.columns and "Quarter" in comp.columns:
        qtr = comp.groupby(["Year","Quarter"]).agg(Revenue=("Revenue","sum"), Profit=("Profit","sum")).round(2).reset_index()
        results["revenue_by_quarter"] = qtr.to_dict("records")

    # ── Revenue by Month ─────────────────────────────────────
    if "Month" in comp.columns:
        mo = comp.groupby(["Year","Month","Month_Name"]).agg(
            Revenue=("Revenue","sum"), Orders=("Sales_ID","count")
        ).round(2).reset_index()
        results["revenue_by_month"] = mo.to_dict("records")

    # ── Top 10 Products ──────────────────────────────────────
    if "Product_Name" in comp.columns:
        top_prod = comp.groupby(["Product_ID","Product_Name","Category"]).agg(
            Revenue=("Revenue","sum"), Units=("Quantity","sum"), Profit=("Profit","sum")
        ).round(2).reset_index().nlargest(10,"Revenue")
        top_prod["Rank"] = range(1,11)
        results["top_10_products"] = top_prod.to_dict("records")
        print(f"  Top Products computed")

    # ── Category Performance ─────────────────────────────────
    if "Category" in comp.columns:
        cat = comp.groupby("Category").agg(
            Revenue=("Revenue","sum"), Cost=("Cost","sum"),
            Profit=("Profit","sum"), Units=("Quantity","sum")
        ).round(2).reset_index()
        cat["Margin_Pct"] = (cat["Profit"]/cat["Revenue"]*100).round(2)
        cat["Revenue_Share_Pct"] = (cat["Revenue"]/cat["Revenue"].sum()*100).round(2)
        cat = cat.sort_values("Revenue", ascending=False)
        results["category_performance"] = cat.to_dict("records")
        print(f"  Categories: {len(cat)}")

    # ── Regional Performance ─────────────────────────────────
    if "Continent" in comp.columns:
        reg = comp.groupby(["Continent","Region_Name"]).agg(
            Revenue=("Revenue","sum"), Profit=("Profit","sum"), Orders=("Sales_ID","count")
        ).round(2).reset_index()
        reg["Margin_Pct"] = (reg["Profit"]/reg["Revenue"]*100).round(2)
        reg = reg.sort_values("Revenue", ascending=False)
        results["regional_performance"] = reg.to_dict("records")
        print(f"  Regions: {len(reg)}")

    # ── Country Performance ──────────────────────────────────
    if "Country" in comp.columns:
        cty = comp.groupby("Country").agg(
            Revenue=("Revenue","sum"), Profit=("Profit","sum"), Orders=("Sales_ID","count")
        ).round(2).reset_index().nlargest(20,"Revenue")
        results["top_20_countries"] = cty.to_dict("records")

    # ── Channel Performance ───────────────────────────────────
    ch = comp.groupby("Sales_Channel").agg(
        Revenue=("Revenue","sum"), Orders=("Sales_ID","count"),
        Avg_Order=("Revenue","mean")
    ).round(2).reset_index()
    results["channel_performance"] = ch.to_dict("records")

    # Save
    with open(f"{OUT}/sales_analytics.json","w") as f:
        json.dump(results, f, indent=2, default=str)
    print(f"\n  ✅ Saved: sales_analytics.json")
    return results

if __name__ == "__main__":
    run_sales_analytics()
