"""
EBCC - ML Module 2: Demand Forecasting
Models: Random Forest Regressor, XGBoost Regressor
Target: Units Dispatched (proxy for demand)
"""
import pandas as pd
import numpy as np
import json, os, warnings
warnings.filterwarnings("ignore")

from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.preprocessing import LabelEncoder
import xgboost as xgb

OUT_ML = r"d:\EBCC - Data Analysis\09_outputs\ml_results"
os.makedirs(OUT_ML, exist_ok=True)

def load_clean(name):
    p = rf"d:\EBCC - Data Analysis\03_etl\clean_data\{name}_clean.csv"
    return pd.read_csv(p) if os.path.exists(p) else pd.DataFrame()

def evaluate(name, y_true, y_pred):
    mae  = round(mean_absolute_error(y_true, y_pred), 4)
    rmse = round(np.sqrt(mean_squared_error(y_true, y_pred)), 4)
    r2   = round(r2_score(y_true, y_pred), 4)
    print(f"    {name:<30} MAE={mae:>10.2f}  RMSE={rmse:>10.2f}  R²={r2:.4f}")
    return {"model": name, "MAE": mae, "RMSE": rmse, "R2": r2}

def run_demand_forecasting():
    print("="*55)
    print(" ML MODULE 2 — DEMAND FORECASTING")
    print("="*55)

    inv  = load_clean("fact_inventory")
    dates = load_clean("dim_date")
    prod  = load_clean("dim_product")

    if inv.empty:
        print("  ❌ No inventory data."); return {}

    df = inv.copy()
    if not dates.empty:
        df = df.merge(dates[["Date_ID","Year","Quarter","Month","Week"]], on="Date_ID", how="left")
    if not prod.empty:
        df = df.merge(prod[["Product_ID","Category","Sub_Category","Unit_Price","Unit_Cost"]], on="Product_ID", how="left")

    le = LabelEncoder()
    for col in ["Category","Sub_Category","Inventory_Status","Stock_Health"]:
        if col in df.columns:
            df[col] = le.fit_transform(df[col].astype(str))

    target = "Units_Dispatched"
    feature_cols = ["Year","Quarter","Month","Stock_Level","Reorder_Level",
                    "Max_Stock_Level","Units_Received","Days_On_Hand",
                    "Category","Product_ID","Warehouse_ID"]
    feature_cols = [c for c in feature_cols if c in df.columns]

    df = df.dropna(subset=feature_cols + [target])
    X = df[feature_cols]
    y = df[target]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    print(f"  Train: {len(X_train)} | Test: {len(X_test)}")

    results = {"task": "Demand Forecasting", "target": target, "models": []}

    print("\n  Training Random Forest...")
    rf = RandomForestRegressor(n_estimators=200, max_depth=10, n_jobs=-1, random_state=42)
    rf.fit(X_train, y_train)
    results["models"].append(evaluate("Random Forest Regressor", y_test, rf.predict(X_test)))

    print("  Training XGBoost...")
    xgb_m = xgb.XGBRegressor(n_estimators=300, max_depth=8, learning_rate=0.05,
                               subsample=0.8, random_state=42, verbosity=0)
    xgb_m.fit(X_train, y_train)
    results["models"].append(evaluate("XGBoost Regressor", y_test, xgb_m.predict(X_test)))

    # Feature importance
    fi = dict(zip(X.columns, rf.feature_importances_.round(4)))
    results["feature_importance"] = dict(sorted(fi.items(), key=lambda x: x[1], reverse=True))

    best = min(results["models"], key=lambda x: x["RMSE"])
    results["best_model"] = best["model"]
    print(f"\n  🏆 Best: {best['model']} (RMSE={best['RMSE']:.2f}, R²={best['R2']:.4f})")

    # Reorder suggestions: products where stock < reorder_level
    inv_raw = load_clean("fact_inventory")
    if not inv_raw.empty and "Reorder_Level" in inv_raw.columns:
        reorder = inv_raw[inv_raw["Stock_Level"] < inv_raw["Reorder_Level"]].groupby("Product_ID").agg(
            Avg_Stock=("Stock_Level","mean"),
            Reorder_Level=("Reorder_Level","mean"),
            Warehouses_Affected=("Warehouse_ID","nunique")
        ).round(2).reset_index()
        reorder["Suggested_Order_Qty"] = (reorder["Reorder_Level"] - reorder["Avg_Stock"]).clip(lower=0).round(0)
        results["reorder_suggestions_count"] = int(len(reorder))
        reorder.to_csv(f"{OUT_ML}/reorder_suggestions.csv", index=False)
        print(f"  📦 Reorder suggestions: {len(reorder)} products")

    with open(f"{OUT_ML}/demand_forecasting_results.json","w") as f:
        json.dump(results, f, indent=2)
    print(f"  ✅ Saved: demand_forecasting_results.json")
    return results

if __name__ == "__main__":
    run_demand_forecasting()
