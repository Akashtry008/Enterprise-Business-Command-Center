"""
EBCC - ML Module 1: Revenue & Profit Forecasting
Models: Random Forest Regressor, XGBoost Regressor
Metrics: MAE, RMSE, R²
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

OUT_ML  = r"d:\EBCC - Data Analysis\09_outputs\ml_results"
OUT_MDL = r"d:\EBCC - Data Analysis\05_ml\saved_models"
os.makedirs(OUT_ML, exist_ok=True)
os.makedirs(OUT_MDL, exist_ok=True)

def load_clean(name):
    p = rf"d:\EBCC - Data Analysis\03_etl\clean_data\{name}_clean.csv"
    return pd.read_csv(p) if os.path.exists(p) else pd.DataFrame()

def evaluate(name, y_true, y_pred):
    mae  = round(mean_absolute_error(y_true, y_pred), 4)
    rmse = round(np.sqrt(mean_squared_error(y_true, y_pred)), 4)
    r2   = round(r2_score(y_true, y_pred), 4)
    print(f"    {name:<30} MAE={mae:>12,.2f}  RMSE={rmse:>12,.2f}  R²={r2:.4f}")
    return {"model": name, "MAE": mae, "RMSE": rmse, "R2": r2}

def build_sales_features(sales, dates, prod, region):
    df = sales[sales["Order_Status"] == "Completed"].copy()
    if not dates.empty:
        df = df.merge(dates[["Date_ID","Year","Quarter","Month","Week","Is_Weekend"]], on="Date_ID", how="left")
    if not prod.empty:
        df = df.merge(prod[["Product_ID","Category","Sub_Category","Unit_Price","Unit_Cost"]], on="Product_ID", how="left")
    if not region.empty:
        df = df.merge(region[["Region_ID","Continent"]], on="Region_ID", how="left")

    le = LabelEncoder()
    for col in ["Sales_Channel","Order_Status","Category","Sub_Category","Continent"]:
        if col in df.columns:
            df[col] = le.fit_transform(df[col].astype(str))

    feature_cols = ["Year","Quarter","Month","Week","Quantity","Unit_Price","Discount_Pct",
                    "Sales_Channel","Category","Region_ID","Continent"]
    feature_cols = [c for c in feature_cols if c in df.columns]
    df = df.dropna(subset=feature_cols + ["Revenue"])
    return df[feature_cols], df["Revenue"], df["Profit"] if "Profit" in df.columns else None

def run_revenue_forecasting():
    print("="*55)
    print(" ML MODULE 1 — REVENUE FORECASTING")
    print("="*55)

    sales  = load_clean("fact_sales")
    dates  = load_clean("dim_date")
    prod   = load_clean("dim_product")
    region = load_clean("dim_region")

    if sales.empty:
        print("  ❌ No sales data."); return {}

    X, y_rev, y_pft = build_sales_features(sales, dates, prod, region)
    X_train, X_test, y_train, y_test = train_test_split(X, y_rev, test_size=0.2, random_state=42)
    print(f"  Train: {len(X_train)} | Test: {len(X_test)} | Features: {list(X.columns)}")

    results = {"task": "Revenue Forecasting", "target": "Revenue", "models": []}

    # Random Forest
    print("\n  [Revenue] Training Random Forest...")
    rf = RandomForestRegressor(n_estimators=200, max_depth=12, min_samples_split=5,
                                n_jobs=-1, random_state=42)
    rf.fit(X_train, y_train)
    rf_pred = rf.predict(X_test)
    results["models"].append(evaluate("Random Forest Regressor", y_test, rf_pred))

    # XGBoost
    print("  [Revenue] Training XGBoost...")
    xgb_model = xgb.XGBRegressor(n_estimators=300, max_depth=8, learning_rate=0.05,
                                   subsample=0.8, colsample_bytree=0.8,
                                   random_state=42, verbosity=0)
    xgb_model.fit(X_train, y_train)
    xgb_pred = xgb_model.predict(X_test)
    results["models"].append(evaluate("XGBoost Regressor", y_test, xgb_pred))

    # Feature importance (RF)
    fi = dict(zip(X.columns, rf.feature_importances_.round(4)))
    fi = dict(sorted(fi.items(), key=lambda x: x[1], reverse=True))
    results["feature_importance_rf"] = fi

    # Best model
    best = min(results["models"], key=lambda x: x["RMSE"])
    results["best_model"] = best["model"]
    print(f"\n  🏆 Best: {best['model']} (RMSE={best['RMSE']:,.2f}, R²={best['R2']:.4f})")

    # ── PROFIT PREDICTION ────────────────────────────────────
    if y_pft is not None:
        print("\n  [Profit] Training Random Forest...")
        _, _, y_pft_train, y_pft_test = train_test_split(X, y_pft, test_size=0.2, random_state=42) if y_pft is not None else (None,None,None,None)
        # Realign
        y_pft_aligned = y_pft.loc[X.index]
        X2_tr, X2_te, yp_tr, yp_te = train_test_split(X, y_pft_aligned, test_size=0.2, random_state=42)

        profit_results = {"task": "Profit Prediction", "target": "Profit", "models": []}
        rf_p = RandomForestRegressor(n_estimators=200, max_depth=10, n_jobs=-1, random_state=42)
        rf_p.fit(X2_tr, yp_tr)
        profit_results["models"].append(evaluate("Random Forest Regressor", yp_te, rf_p.predict(X2_te)))

        xgb_p = xgb.XGBRegressor(n_estimators=200, max_depth=6, learning_rate=0.1, random_state=42, verbosity=0)
        xgb_p.fit(X2_tr, yp_tr)
        profit_results["models"].append(evaluate("XGBoost Regressor", yp_te, xgb_p.predict(X2_te)))

        best_p = min(profit_results["models"], key=lambda x: x["RMSE"])
        profit_results["best_model"] = best_p["model"]
        print(f"\n  🏆 Best Profit: {best_p['model']} (RMSE={best_p['RMSE']:,.2f})")

        with open(f"{OUT_ML}/profit_prediction_results.json","w") as f:
            json.dump(profit_results, f, indent=2)

    with open(f"{OUT_ML}/revenue_forecasting_results.json","w") as f:
        json.dump(results, f, indent=2)
    print(f"\n  ✅ Saved results to: {OUT_ML}")
    return results

if __name__ == "__main__":
    run_revenue_forecasting()
