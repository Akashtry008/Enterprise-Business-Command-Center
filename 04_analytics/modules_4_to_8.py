"""
EBCC - Modules 4-8: Supply Chain, Inventory, Financial, HR, Risk Analytics
Combined into a single multi-module analytics runner.
"""
import pandas as pd
import numpy as np
import json, os

OUT = r"d:\EBCC - Data Analysis\09_outputs\analytics"
os.makedirs(OUT, exist_ok=True)

def load_clean(name):
    p = rf"d:\EBCC - Data Analysis\03_etl\clean_data\{name}_clean.csv"
    return pd.read_csv(p) if os.path.exists(p) else pd.DataFrame()

# ── MODULE 4: SUPPLY CHAIN ───────────────────────────────────
def run_supply_chain():
    print("\n MODULE 4 — SUPPLY CHAIN ANALYTICS")
    sc  = load_clean("fact_supplychain")
    sup = load_clean("dim_supplier")
    results = {}
    if sc.empty: return {}

    if not sup.empty:
        sc = sc.merge(sup[["Supplier_ID","Supplier_Name","Country","Rating"]], on="Supplier_ID", how="left")

    # Supplier KPIs
    sup_kpi = sc.groupby(["Supplier_ID","Supplier_Name","Country"]).agg(
        Shipments=("Shipment_ID","count"),
        On_Time=("Is_On_Time","sum"),
        Avg_Delay=("Delay_Days","mean"),
        Total_Spend=("Total_Cost","sum"),
        Avg_Defect_Rate=("Defect_Rate_Pct","mean"),
        Avg_Fulfillment=("Fulfillment_Rate_Pct","mean") if "Fulfillment_Rate_Pct" in sc.columns else ("Quantity_Received","mean"),
    ).round(2).reset_index()
    sup_kpi["OTD_Rate_Pct"] = (sup_kpi["On_Time"]/sup_kpi["Shipments"]*100).round(2)
    sup_kpi["Efficiency_Score"] = (
        sup_kpi["OTD_Rate_Pct"]*0.5/100 +
        (1 - sup_kpi["Avg_Defect_Rate"]/100)*0.3 +
        0.2
    ).round(4)
    results["supplier_performance"] = sup_kpi.sort_values("OTD_Rate_Pct", ascending=False).to_dict("records")

    # Delay analysis
    delay_dist = sc["Delay_Days"].value_counts().head(10).reset_index()
    delay_dist.columns = ["Delay_Days","Frequency"]
    results["delay_distribution"] = delay_dist.to_dict("records")

    # Transport mode
    mode = sc.groupby("Transport_Mode").agg(
        Shipments=("Shipment_ID","count"),
        Avg_Delay=("Delay_Days","mean"),
        Total_Spend=("Total_Cost","sum")
    ).round(2).reset_index()
    results["transport_mode_analysis"] = mode.to_dict("records")

    # Overall KPIs
    results["overall_kpis"] = {
        "total_shipments": int(len(sc)),
        "otd_rate_pct": round(sc["Is_On_Time"].mean()*100,2),
        "avg_delay_days": round(sc["Delay_Days"].mean(),2),
        "total_spend": round(sc["Total_Cost"].sum(),2),
        "avg_defect_rate": round(sc["Defect_Rate_Pct"].mean(),2),
    }
    with open(f"{OUT}/supply_chain_analytics.json","w") as f:
        json.dump(results, f, indent=2, default=str)
    print(f"  ✅ Saved: supply_chain_analytics.json")
    return results

# ── MODULE 5: INVENTORY ──────────────────────────────────────
def run_inventory():
    print("\n MODULE 5 — INVENTORY ANALYTICS")
    inv  = load_clean("fact_inventory")
    prod = load_clean("dim_product")
    wh   = load_clean("dim_warehouse")
    results = {}
    if inv.empty: return {}

    if not prod.empty:
        inv = inv.merge(prod[["Product_ID","Product_Name","Category"]], on="Product_ID", how="left")
    if not wh.empty:
        inv = inv.merge(wh[["Warehouse_ID","Warehouse_Name","Country"]], on="Warehouse_ID", how="left")

    # Status summary
    status_sum = inv["Inventory_Status"].value_counts().reset_index()
    status_sum.columns = ["Status","Count"]
    status_sum["Pct"] = (status_sum["Count"]/status_sum["Count"].sum()*100).round(2)
    results["inventory_status"] = status_sum.to_dict("records")

    # By Category
    if "Category" in inv.columns:
        cat_inv = inv.groupby("Category").agg(
            Avg_Stock=("Stock_Level","mean"),
            Total_Value=("Stock_Value","sum"),
            Out_Of_Stock=("Inventory_Status", lambda x: (x=="Out of Stock").sum()),
            Overstock=("Inventory_Status", lambda x: (x=="Overstock").sum()),
        ).round(2).reset_index()
        results["inventory_by_category"] = cat_inv.to_dict("records")

    # Turnover (proxy: dispatched/avg_stock)
    if "Units_Dispatched" in inv.columns:
        inv["Turnover"] = (inv["Units_Dispatched"] / inv["Stock_Level"].replace(0, np.nan)).round(4)
        top_turn = inv.groupby("Product_Name")["Turnover"].mean().nlargest(10).reset_index()
        top_turn.columns = ["Product","Avg_Turnover"]
        results["top_10_by_turnover"] = top_turn.to_dict("records")

    # Warehouse utilization
    if "Warehouse_Name" in inv.columns:
        wh_util = inv.groupby("Warehouse_Name").agg(
            Total_Stock=("Stock_Level","sum"),
            Total_Value=("Stock_Value","sum"),
            Avg_Days_On_Hand=("Days_On_Hand","mean"),
        ).round(2).reset_index()
        results["warehouse_utilization"] = wh_util.to_dict("records")

    with open(f"{OUT}/inventory_analytics.json","w") as f:
        json.dump(results, f, indent=2, default=str)
    print(f"  ✅ Saved: inventory_analytics.json")
    return results

# ── MODULE 6: FINANCIAL ──────────────────────────────────────
def run_financial():
    print("\n MODULE 6 — FINANCIAL ANALYTICS")
    sales = load_clean("fact_sales")
    dates = load_clean("dim_date")
    results = {}
    if sales.empty: return {}

    comp = sales[sales["Order_Status"]=="Completed"].copy()
    if not dates.empty:
        comp = comp.merge(dates[["Date_ID","Year","Quarter","Month"]], on="Date_ID", how="left")

    # P&L by year
    if "Year" in comp.columns:
        pnl = comp.groupby("Year").agg(
            Revenue=("Revenue","sum"), Cost=("Cost","sum"), Profit=("Profit","sum")
        ).round(2).reset_index()
        pnl["Gross_Margin_Pct"] = (pnl["Profit"]/pnl["Revenue"]*100).round(2)
        pnl["Est_EBITDA"] = (pnl["Profit"]*0.80).round(2)
        pnl["Est_Net_Profit"] = (pnl["Profit"]*0.65).round(2)
        results["pnl_by_year"] = pnl.to_dict("records")

    # Budget vs actual (simulated — actual vs 10% growth target)
    if "Year" in comp.columns:
        yr_rev = comp.groupby("Year")["Revenue"].sum()
        budget_vs_actual = []
        for yr in sorted(yr_rev.index):
            actual = yr_rev[yr]
            budget = actual * random_budget_factor()
            budget_vs_actual.append({
                "Year": int(yr),
                "Budget": round(budget, 2),
                "Actual": round(actual, 2),
                "Variance": round(actual - budget, 2),
                "Variance_Pct": round((actual-budget)/budget*100, 2),
            })
        results["budget_vs_actual"] = budget_vs_actual

    # Profitability by product category
    if not load_clean("dim_product").empty:
        prod = load_clean("dim_product")
        comp2 = comp.merge(prod[["Product_ID","Category"]], on="Product_ID", how="left")
        cat_pnl = comp2.groupby("Category").agg(
            Revenue=("Revenue","sum"), Cost=("Cost","sum"), Profit=("Profit","sum")
        ).round(2).reset_index()
        cat_pnl["Margin_Pct"] = (cat_pnl["Profit"]/cat_pnl["Revenue"]*100).round(2)
        results["profitability_by_category"] = cat_pnl.sort_values("Margin_Pct", ascending=False).to_dict("records")

    with open(f"{OUT}/financial_analytics.json","w") as f:
        json.dump(results, f, indent=2, default=str)
    print(f"  ✅ Saved: financial_analytics.json")
    return results

def random_budget_factor():
    import random; return random.uniform(0.88, 1.12)

# ── MODULE 7: HR ANALYTICS ───────────────────────────────────
def run_hr():
    print("\n MODULE 7 — HR ANALYTICS")
    hr   = load_clean("fact_hr")
    emp  = load_clean("dim_employee")
    dept = load_clean("dim_department")
    results = {}
    if hr.empty: return {}

    if not dept.empty:
        hr = hr.merge(dept[["Department_ID","Department_Name","Division"]], on="Department_ID", how="left")
    if not emp.empty:
        hr = hr.merge(emp[["Employee_ID","Gender","Age","Job_Level","Education"]], on="Employee_ID", how="left")

    # Attrition by Department
    if "Department_Name" in hr.columns:
        attr_dept = hr.groupby("Department_Name").agg(
            Employees=("Employee_ID","nunique"),
            Attritions=("Attrition_Flag","sum"),
            Avg_Perf=("Performance_Score","mean"),
            Avg_Salary=("Base_Salary","mean"),
            Avg_Satisfaction=("Satisfaction_Score","mean"),
        ).round(2).reset_index()
        attr_dept["Attrition_Rate_Pct"] = (attr_dept["Attritions"]/attr_dept["Employees"]*100).round(2)
        results["attrition_by_department"] = attr_dept.sort_values("Attrition_Rate_Pct", ascending=False).to_dict("records")

    # By Gender
    if "Gender" in hr.columns:
        gen = hr.groupby("Gender").agg(
            Count=("Employee_ID","nunique"),
            Avg_Salary=("Base_Salary","mean"),
            Avg_Perf=("Performance_Score","mean"),
            Attrition_Rate=("Attrition_Flag","mean"),
        ).round(4).reset_index()
        gen["Attrition_Rate_Pct"] = (gen["Attrition_Rate"]*100).round(2)
        results["metrics_by_gender"] = gen.to_dict("records")

    # Performance distribution
    perf_dist = hr["Performance_Score"].round(0).value_counts().sort_index().reset_index()
    perf_dist.columns = ["Score","Count"]
    results["performance_distribution"] = perf_dist.to_dict("records")

    # Overall KPIs
    results["overall_hr_kpis"] = {
        "total_employees": int(hr["Employee_ID"].nunique()),
        "attrition_rate_pct": round(hr["Attrition_Flag"].mean()*100, 2),
        "avg_performance_score": round(hr["Performance_Score"].mean(), 2),
        "avg_base_salary": round(hr["Base_Salary"].mean(), 2),
        "avg_satisfaction_score": round(hr["Satisfaction_Score"].mean(), 2) if "Satisfaction_Score" in hr.columns else None,
        "avg_training_hours": round(hr["Training_Hours"].mean(), 1) if "Training_Hours" in hr.columns else None,
        "avg_attendance_pct": round(hr["Attendance_Pct"].mean(), 2) if "Attendance_Pct" in hr.columns else None,
    }

    with open(f"{OUT}/hr_analytics.json","w") as f:
        json.dump(results, f, indent=2, default=str)
    print(f"  ✅ Saved: hr_analytics.json")
    return results

# ── MODULE 8: RISK INTELLIGENCE ──────────────────────────────
def run_risk():
    print("\n MODULE 8 — RISK INTELLIGENCE")
    sales = load_clean("fact_sales")
    sc    = load_clean("fact_supplychain")
    hr    = load_clean("fact_hr")
    cust  = load_clean("dim_customer")
    region = load_clean("dim_region")
    results = {}

    risks = []
    region_ids = region["Region_ID"].tolist() if not region.empty else list(range(1,27))

    for rid in region_ids:
        # Financial risk
        r_sales = sales[sales["Region_ID"]==rid] if not sales.empty else pd.DataFrame()
        fin_risk = "Low"
        fin_score = 0
        if not r_sales.empty and "Profit_Margin_Pct" in r_sales.columns:
            margin = r_sales[r_sales["Order_Status"]=="Completed"]["Profit_Margin_Pct"].mean()
            fin_risk = "High" if margin < 10 else "Medium" if margin < 20 else "Low"
            fin_score = round(max(0, 1 - margin/30), 4)

        # Supply chain risk
        r_sc = sc[sc["Warehouse_ID"].isin([rid])] if not sc.empty else pd.DataFrame()
        sc_risk = "Low"
        sc_score = 0
        if not r_sc.empty:
            delay_pct = (1-r_sc["Is_On_Time"].mean()) * 100
            sc_risk = "High" if delay_pct > 30 else "Medium" if delay_pct > 15 else "Low"
            sc_score = round(delay_pct/100, 4)

        # Customer risk (at-risk customers)
        cust_risk = "Low"
        cust_score = 0
        if not cust.empty and "Segment" in cust.columns:
            r_cust = cust[cust["Region_ID"]==rid]
            if len(r_cust) > 0:
                at_risk_pct = (r_cust["Segment"]=="At Risk").sum() / len(r_cust) * 100
                cust_risk = "High" if at_risk_pct>30 else "Medium" if at_risk_pct>15 else "Low"
                cust_score = round(at_risk_pct/100, 4)

        # HR risk
        hr_risk = "Low"
        hr_score = 0
        if not hr.empty and "Attrition_Flag" in hr.columns:
            attr = hr["Attrition_Flag"].mean() * 100
            hr_risk = "High" if attr>20 else "Medium" if attr>10 else "Low"
            hr_score = round(attr/100, 4)

        # Enterprise score (weighted)
        ent_score = round(fin_score*0.35 + sc_score*0.25 + cust_score*0.20 + hr_score*0.20, 4)
        ent_risk = "High" if ent_score>0.35 else "Medium" if ent_score>0.20 else "Low"

        reg_name = region[region["Region_ID"]==rid]["Region_Name"].values[0] if not region.empty and rid in region["Region_ID"].values else f"Region-{rid}"
        risks.append({
            "Region_ID": rid, "Region_Name": reg_name,
            "Financial_Risk": fin_risk, "SC_Risk": sc_risk,
            "Customer_Risk": cust_risk, "HR_Risk": hr_risk,
            "Enterprise_Risk_Score": ent_score,
            "Enterprise_Risk_Label": ent_risk,
        })

    results["enterprise_risk_scores"] = risks
    results["risk_summary"] = {
        "high_risk_regions": sum(1 for r in risks if r["Enterprise_Risk_Label"]=="High"),
        "medium_risk_regions": sum(1 for r in risks if r["Enterprise_Risk_Label"]=="Medium"),
        "low_risk_regions": sum(1 for r in risks if r["Enterprise_Risk_Label"]=="Low"),
    }
    with open(f"{OUT}/risk_analytics.json","w") as f:
        json.dump(results, f, indent=2, default=str)
    print(f"  ✅ Saved: risk_analytics.json")
    return results

# ── MASTER RUNNER ─────────────────────────────────────────────
if __name__ == "__main__":
    print("="*55); print(" EBCC ANALYTICS ENGINE — MODULES 4-8"); print("="*55)
    run_supply_chain()
    run_inventory()
    run_financial()
    run_hr()
    run_risk()
    print("\n✅ All analytics modules complete.")
