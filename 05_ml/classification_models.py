"""
EBCC - ML Module 3: Attrition Prediction + Customer Segmentation + Risk Classification
Models: Logistic Regression, Random Forest Classifier, XGBoost Classifier, K-Means
"""
import pandas as pd
import numpy as np
import json, os, warnings
warnings.filterwarnings("ignore")

from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.cluster import KMeans
from sklearn.model_selection import train_test_split
from sklearn.metrics import (accuracy_score, precision_score, recall_score,
                              f1_score, classification_report)
from sklearn.preprocessing import LabelEncoder, StandardScaler
import xgboost as xgb

OUT_ML = r"d:\EBCC - Data Analysis\09_outputs\ml_results"
os.makedirs(OUT_ML, exist_ok=True)

def load_clean(name):
    p = rf"d:\EBCC - Data Analysis\03_etl\clean_data\{name}_clean.csv"
    return pd.read_csv(p) if os.path.exists(p) else pd.DataFrame()

def eval_clf(name, y_true, y_pred):
    acc  = round(accuracy_score(y_true, y_pred), 4)
    prec = round(precision_score(y_true, y_pred, zero_division=0), 4)
    rec  = round(recall_score(y_true, y_pred, zero_division=0), 4)
    f1   = round(f1_score(y_true, y_pred, zero_division=0), 4)
    print(f"    {name:<35} Acc={acc:.4f}  Prec={prec:.4f}  Rec={rec:.4f}  F1={f1:.4f}")
    return {"model": name, "Accuracy": acc, "Precision": prec, "Recall": rec, "F1": f1}

# ── ATTRITION PREDICTION ─────────────────────────────────────
def run_attrition_prediction():
    print("="*55)
    print(" ML MODULE 3A — ATTRITION PREDICTION")
    print("="*55)

    hr  = load_clean("fact_hr")
    emp = load_clean("dim_employee")

    if hr.empty: print("  ❌ No HR data."); return {}

    df = hr.copy()
    if not emp.empty:
        df = df.merge(emp[["Employee_ID","Gender","Age","Job_Level","Education"]], on="Employee_ID", how="left")

    le = LabelEncoder()
    for col in ["Gender","Job_Level","Education","Attrition_Risk_Label"]:
        if col in df.columns:
            df[col] = le.fit_transform(df[col].astype(str))

    target = "Attrition_Flag"
    features = ["Base_Salary","Performance_Score","Training_Hours","Overtime_Hours",
                "Attendance_Pct","Satisfaction_Score","Age","Job_Level",
                "Attrition_Risk_Score","Productivity_Index"]
    features = [c for c in features if c in df.columns]

    df = df.dropna(subset=features + [target])
    X = df[features].astype(float)
    y = df[target].astype(int)

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
    print(f"  Train: {len(X_train)} | Test: {len(X_test)} | Attrition rate: {y.mean()*100:.1f}%")

    scaler = StandardScaler()
    X_tr_s = scaler.fit_transform(X_train)
    X_te_s = scaler.transform(X_test)

    results = {"task": "Attrition Prediction", "target": target, "models": []}

    # Logistic Regression
    lr = LogisticRegression(max_iter=1000, random_state=42, C=1.0)
    lr.fit(X_tr_s, y_train)
    results["models"].append(eval_clf("Logistic Regression", y_test, lr.predict(X_te_s)))

    # Random Forest
    rf = RandomForestClassifier(n_estimators=200, max_depth=10, n_jobs=-1, random_state=42)
    rf.fit(X_train, y_train)
    results["models"].append(eval_clf("Random Forest Classifier", y_test, rf.predict(X_test)))

    # XGBoost
    scale_pos = int((y==0).sum() / (y==1).sum()) if (y==1).sum() > 0 else 1
    xgb_m = xgb.XGBClassifier(n_estimators=200, max_depth=6, learning_rate=0.1,
                                scale_pos_weight=scale_pos, use_label_encoder=False,
                                eval_metric="logloss", random_state=42, verbosity=0)
    xgb_m.fit(X_train, y_train)
    results["models"].append(eval_clf("XGBoost Classifier", y_test, xgb_m.predict(X_test)))

    best = max(results["models"], key=lambda x: x["F1"])
    results["best_model"] = best["model"]
    results["feature_importance_rf"] = dict(zip(features, rf.feature_importances_.round(4)))
    print(f"\n  🏆 Best: {best['model']} (F1={best['F1']:.4f})")

    with open(f"{OUT_ML}/attrition_prediction_results.json","w") as f:
        json.dump(results, f, indent=2)
    print(f"  ✅ Saved: attrition_prediction_results.json")
    return results

# ── CUSTOMER SEGMENTATION ─────────────────────────────────────
def run_customer_segmentation():
    print("\n" + "="*55)
    print(" ML MODULE 3B — CUSTOMER SEGMENTATION (K-MEANS)")
    print("="*55)

    cust  = load_clean("dim_customer")
    sales = load_clean("fact_sales")

    if cust.empty or sales.empty: print("  ❌ Missing data."); return {}

    comp = sales[sales["Order_Status"]=="Completed"]
    cust_agg = comp.groupby("Customer_ID").agg(
        Total_Revenue=("Revenue","sum"),
        Total_Orders=("Sales_ID","count"),
        Avg_Order=("Revenue","mean"),
        Total_Profit=("Profit","sum") if "Profit" in comp.columns else ("Revenue","mean"),
    ).reset_index()

    if "Recency" in cust.columns:
        cust_agg = cust_agg.merge(cust[["Customer_ID","Recency","CLV"]], on="Customer_ID", how="left")

    features = ["Total_Revenue","Total_Orders","Avg_Order"]
    if "Recency" in cust_agg.columns: features.append("Recency")
    if "CLV" in cust_agg.columns: features.append("CLV")

    X = cust_agg[features].fillna(0)
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # Elbow method (k=2..8)
    inertias = []
    for k in range(2,9):
        km = KMeans(n_clusters=k, init="k-means++", n_init=10, random_state=42)
        km.fit(X_scaled)
        inertias.append({"k": k, "inertia": round(km.inertia_, 2)})

    # Final model k=4
    km4 = KMeans(n_clusters=4, init="k-means++", n_init=20, random_state=42)
    cust_agg["Cluster"] = km4.fit_predict(X_scaled)

    # Label clusters by revenue
    cluster_means = cust_agg.groupby("Cluster")["Total_Revenue"].mean().rank(ascending=False)
    labels_map = {int(idx): label for idx, label in zip(
        cluster_means.index, ["VIP","High Value","Medium Value","At Risk"]
    ) if int(cluster_means[idx]) <= 4}
    # Simple sort
    cluster_order = cust_agg.groupby("Cluster")["Total_Revenue"].mean().sort_values(ascending=False)
    label_names   = ["VIP","High Value","Medium Value","At Risk"]
    cluster_label_map = {int(c): label_names[i] for i, c in enumerate(cluster_order.index)}
    cust_agg["Segment_Label"] = cust_agg["Cluster"].map(cluster_label_map)

    summary = cust_agg.groupby("Segment_Label").agg(
        Count=("Customer_ID","count"),
        Avg_Revenue=("Total_Revenue","mean"),
        Avg_Orders=("Total_Orders","mean"),
    ).round(2).reset_index()

    results = {
        "task": "Customer Segmentation",
        "algorithm": "K-Means (k=4)",
        "n_customers": len(cust_agg),
        "elbow_data": inertias,
        "segment_summary": summary.to_dict("records"),
        "inertia_k4": round(km4.inertia_, 2),
        "features_used": features,
    }

    cust_agg[["Customer_ID","Cluster","Segment_Label"] + features].to_csv(
        f"{OUT_ML}/customer_segments.csv", index=False
    )
    print(f"  Segments: {summary['Segment_Label'].tolist()}")
    print(f"  Inertia (k=4): {km4.inertia_:.2f}")

    with open(f"{OUT_ML}/customer_segmentation_results.json","w") as f:
        json.dump(results, f, indent=2)
    print(f"  ✅ Saved: customer_segmentation_results.json")
    return results

# ── RISK CLASSIFICATION ───────────────────────────────────────
def run_risk_classification():
    print("\n" + "="*55)
    print(" ML MODULE 3C — RISK CLASSIFICATION")
    print("="*55)

    sales  = load_clean("fact_sales")
    sc     = load_clean("fact_supplychain")

    if sales.empty: print("  ❌ No data."); return {}

    comp = sales[sales["Order_Status"]=="Completed"].copy()

    # Build risk label: High margin + no discount = Low Risk
    comp["Risk_Label"] = np.where(
        comp["Profit_Margin_Pct"] < 5, 2,           # High Risk
        np.where(comp["Profit_Margin_Pct"] < 15, 1,  # Medium Risk
        0)                                            # Low Risk
    ) if "Profit_Margin_Pct" in comp.columns else np.random.randint(0,3,len(comp))

    features = ["Quantity","Unit_Price","Discount_Pct","Revenue","Cost"]
    if "Profit_Margin_Pct" in comp.columns: features.append("Profit_Margin_Pct")
    for col in ["Sales_Channel","Region_ID"]:
        if col in comp.columns:
            if comp[col].dtype == object:
                comp[col] = LabelEncoder().fit_transform(comp[col].astype(str))
            features.append(col)

    df = comp.dropna(subset=features + ["Risk_Label"])
    X = df[features]
    y = df["Risk_Label"]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
    print(f"  Train: {len(X_train)} | Test: {len(X_test)}")

    scaler  = StandardScaler()
    X_tr_s  = scaler.fit_transform(X_train)
    X_te_s  = scaler.transform(X_test)

    results = {"task": "Risk Classification", "labels": ["Low","Medium","High"], "models": []}

    lr = LogisticRegression(max_iter=1000, random_state=42)
    lr.fit(X_tr_s, y_train)
    results["models"].append(eval_clf("Logistic Regression", y_test, lr.predict(X_te_s)))

    rf = RandomForestClassifier(n_estimators=200, n_jobs=-1, random_state=42)
    rf.fit(X_train, y_train)
    results["models"].append(eval_clf("Random Forest Classifier", y_test, rf.predict(X_test)))

    xgb_m = xgb.XGBClassifier(n_estimators=200, max_depth=6, random_state=42, verbosity=0, use_label_encoder=False, eval_metric="mlogloss")
    xgb_m.fit(X_train, y_train)
    results["models"].append(eval_clf("XGBoost Classifier", y_test, xgb_m.predict(X_test)))

    best = max(results["models"], key=lambda x: x["F1"])
    results["best_model"] = best["model"]
    print(f"\n  🏆 Best: {best['model']} (F1={best['F1']:.4f})")

    with open(f"{OUT_ML}/risk_classification_results.json","w") as f:
        json.dump(results, f, indent=2)
    print(f"  ✅ Saved: risk_classification_results.json")
    return results

if __name__ == "__main__":
    run_attrition_prediction()
    run_customer_segmentation()
    run_risk_classification()
    print("\n✅ All classification & segmentation models complete.")
