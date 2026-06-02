"""
EBCC - ETL Pipeline: Data Transformer
Feature engineering, derived columns, RFM, CLV, and date parts.
"""
import pandas as pd
import numpy as np


class DataTransformer:
    def __init__(self, verbose=True):
        self.verbose = verbose

    def _log(self, msg):
        if self.verbose:
            print(f"  [TRANSFORM] {msg}")

    # ── SALES ───────────────────────────────────────────────
    def transform_sales(self, df: pd.DataFrame) -> pd.DataFrame:
        self._log("Transforming Fact_Sales...")
        df = df.copy()
        # Profit & margin (in case not generated)
        if "Profit" not in df.columns:
            df["Profit"] = df["Revenue"] - df["Cost"]
        if "Profit_Margin_Pct" not in df.columns:
            df["Profit_Margin_Pct"] = ((df["Revenue"] - df["Cost"]) / df["Revenue"].replace(0, np.nan) * 100).round(2)
        # Revenue band
        df["Revenue_Band"] = pd.cut(df["Revenue"],
            bins=[0,500,2000,10000,50000,np.inf],
            labels=["Micro","Small","Medium","Large","Enterprise"])
        df["Is_Discounted"] = df["Discount_Pct"] > 0
        df["Net_Margin_Class"] = pd.cut(df["Profit_Margin_Pct"],
            bins=[-np.inf,0,10,20,35,np.inf],
            labels=["Loss","Low","Moderate","Good","Excellent"])
        self._log(f"  Shape after sales transform: {df.shape}")
        return df

    # ── INVENTORY ───────────────────────────────────────────
    def transform_inventory(self, df: pd.DataFrame) -> pd.DataFrame:
        self._log("Transforming Fact_Inventory...")
        df = df.copy()
        df["Fill_Rate_Pct"] = (df["Stock_Level"] / df["Max_Stock_Level"].replace(0, np.nan) * 100).round(2)
        df["Is_Understocked"] = df["Stock_Level"] < df["Reorder_Level"]
        df["Is_Overstocked"] = df["Stock_Level"] > df["Max_Stock_Level"] * 0.85
        df["Stock_Health"] = np.where(df["Stock_Level"] == 0, "Out of Stock",
            np.where(df["Is_Understocked"], "Understock",
            np.where(df["Is_Overstocked"], "Overstock", "Healthy")))
        return df

    # ── HR ──────────────────────────────────────────────────
    def transform_hr(self, df: pd.DataFrame) -> pd.DataFrame:
        self._log("Transforming Fact_HR...")
        df = df.copy()
        df["Total_Compensation"] = df["Base_Salary"] + df["Bonus"]
        df["Attrition_Risk_Score"] = (
            (5 - df["Performance_Score"]) * 0.3 +
            (5 - df["Satisfaction_Score"]) * 0.4 +
            (df["Overtime_Hours"] / 200) * 0.2 +
            ((100 - df["Attendance_Pct"]) / 100) * 0.1
        ).round(4)
        df["Attrition_Risk_Label"] = pd.cut(df["Attrition_Risk_Score"],
            bins=[0, 0.3, 0.6, np.inf],
            labels=["Low", "Medium", "High"])
        df["Productivity_Index"] = (
            df["Performance_Score"] / 5.0 * 0.5 +
            df["Attendance_Pct"] / 100 * 0.3 +
            (df["Training_Hours"] / 80).clip(0,1) * 0.2
        ).round(4)
        return df

    # ── SUPPLY CHAIN ─────────────────────────────────────────
    def transform_supplychain(self, df: pd.DataFrame) -> pd.DataFrame:
        self._log("Transforming Fact_SupplyChain...")
        df = df.copy()
        df["Fulfillment_Rate_Pct"] = (df["Quantity_Received"] / df["Quantity_Ordered"].replace(0, np.nan) * 100).round(2)
        df["Quality_Score"] = (1 - df["Defect_Rate_Pct"] / 100).round(4)
        df["Delay_Risk"] = pd.cut(df["Delay_Days"],
            bins=[-1, 0, 3, 7, np.inf],
            labels=["No Delay", "Minor", "Moderate", "Severe"])
        df["Supplier_Efficiency"] = (
            df["Is_On_Time"].astype(int) * 0.5 +
            df["Quality_Score"] * 0.3 +
            df["Fulfillment_Rate_Pct"] / 100 * 0.2
        ).round(4)
        return df

    # ── CUSTOMER RFM ─────────────────────────────────────────
    def compute_rfm(self, df_sales: pd.DataFrame, df_dates: pd.DataFrame) -> pd.DataFrame:
        self._log("Computing RFM scores...")
        df = df_sales[df_sales["Order_Status"] == "Completed"].copy()
        df = df.merge(df_dates[["Date_ID","Full_Date"]], on="Date_ID")
        df["Full_Date"] = pd.to_datetime(df["Full_Date"])
        snapshot = df["Full_Date"].max()

        rfm = df.groupby("Customer_ID").agg(
            Last_Purchase=("Full_Date", "max"),
            Frequency=("Sales_ID", "count"),
            Monetary=("Revenue", "sum")
        ).reset_index()
        rfm["Recency"] = (snapshot - rfm["Last_Purchase"]).dt.days

        for col, label in [("Recency","R"),("Frequency","F"),("Monetary","M")]:
            ascending = (col == "Recency")
            rfm[f"{label}_Score"] = pd.qcut(rfm[col], q=5, labels=[5,4,3,2,1] if ascending else [1,2,3,4,5], duplicates="drop").astype(int)

        rfm["RFM_Total"] = rfm["R_Score"] + rfm["F_Score"] + rfm["M_Score"]
        rfm["RFM_Segment"] = pd.cut(rfm["RFM_Total"],
            bins=[0,5,8,11,15],
            labels=["At Risk","Medium Value","High Value","VIP"])
        self._log(f"  RFM computed for {len(rfm)} customers")
        return rfm
