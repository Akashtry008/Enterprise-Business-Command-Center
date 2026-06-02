"""
EBCC - ETL Pipeline: Data Validator
Schema checks, range assertions, referential integrity validation.
"""
import pandas as pd
import numpy as np


class DataValidator:
    def __init__(self, verbose=True):
        self.verbose = verbose
        self.errors = []

    def _log(self, msg):
        if self.verbose:
            print(f"  [VALIDATOR] {msg}")

    def _err(self, msg):
        self.errors.append(msg)
        print(f"  [VALIDATOR] ❌ {msg}")

    def _ok(self, msg):
        if self.verbose:
            print(f"  [VALIDATOR] ✅ {msg}")

    # ── SCHEMA ───────────────────────────────────────────────
    def check_required_columns(self, df, required_cols, table_name):
        missing = [c for c in required_cols if c not in df.columns]
        if missing:
            self._err(f"{table_name}: Missing columns: {missing}")
        else:
            self._ok(f"{table_name}: All required columns present")
        return len(missing) == 0

    # ── NO NULLS IN KEY FIELDS ───────────────────────────────
    def check_no_nulls(self, df, key_cols, table_name):
        for col in key_cols:
            if col not in df.columns:
                continue
            n = df[col].isnull().sum()
            if n > 0:
                self._err(f"{table_name}.{col}: {n} null values in key field")
            else:
                self._ok(f"{table_name}.{col}: No nulls")

    # ── RANGE CHECKS ─────────────────────────────────────────
    def check_range(self, df, col, min_val, max_val, table_name):
        if col not in df.columns:
            return
        n_out = ((df[col] < min_val) | (df[col] > max_val)).sum()
        if n_out > 0:
            self._err(f"{table_name}.{col}: {n_out} values outside [{min_val},{max_val}]")
        else:
            self._ok(f"{table_name}.{col}: All values in range [{min_val},{max_val}]")

    # ── REFERENTIAL INTEGRITY ─────────────────────────────────
    def check_fk(self, df_child, fk_col, df_parent, pk_col, child_name, parent_name):
        if fk_col not in df_child.columns or pk_col not in df_parent.columns:
            return
        orphans = ~df_child[fk_col].isin(df_parent[pk_col])
        n = orphans.sum()
        if n > 0:
            self._err(f"{child_name}.{fk_col} → {parent_name}.{pk_col}: {n} orphan records")
        else:
            self._ok(f"{child_name}.{fk_col} → {parent_name}.{pk_col}: OK")

    # ── VALIDATE ALL TABLES ───────────────────────────────────
    def validate_all(self, tables: dict) -> bool:
        self._log("=== Starting full validation ===")

        # Dim_Date
        if "dim_date" in tables:
            df = tables["dim_date"]
            self.check_required_columns(df, ["Date_ID","Full_Date","Year","Month"], "Dim_Date")
            self.check_no_nulls(df, ["Date_ID","Year","Month"], "Dim_Date")
            self.check_range(df, "Month", 1, 12, "Dim_Date")
            self.check_range(df, "Quarter", 1, 4, "Dim_Date")

        # Fact_Sales
        if "fact_sales" in tables:
            df = tables["fact_sales"]
            self.check_required_columns(df, ["Sales_ID","Date_ID","Customer_ID","Product_ID","Revenue","Cost"], "Fact_Sales")
            self.check_no_nulls(df, ["Sales_ID","Date_ID","Customer_ID","Product_ID"], "Fact_Sales")
            self.check_range(df, "Revenue", 0, 10_000_000, "Fact_Sales")
            self.check_range(df, "Discount_Pct", 0, 100, "Fact_Sales")
            self.check_range(df, "Quantity", 1, 10000, "Fact_Sales")
            if "dim_customer" in tables:
                self.check_fk(df, "Customer_ID", tables["dim_customer"], "Customer_ID", "Fact_Sales", "Dim_Customer")
            if "dim_product" in tables:
                self.check_fk(df, "Product_ID", tables["dim_product"], "Product_ID", "Fact_Sales", "Dim_Product")

        # Fact_HR
        if "fact_hr" in tables:
            df = tables["fact_hr"]
            self.check_required_columns(df, ["Employee_ID","Department_ID","Base_Salary","Performance_Score"], "Fact_HR")
            self.check_range(df, "Performance_Score", 1.0, 5.0, "Fact_HR")
            self.check_range(df, "Attendance_Pct", 0, 100, "Fact_HR")
            self.check_range(df, "Base_Salary", 1000, 2_000_000, "Fact_HR")

        # Fact_Inventory
        if "fact_inventory" in tables:
            df = tables["fact_inventory"]
            self.check_required_columns(df, ["Product_ID","Warehouse_ID","Stock_Level","Reorder_Level"], "Fact_Inventory")
            self.check_range(df, "Stock_Level", 0, 1_000_000, "Fact_Inventory")
            self.check_range(df, "Fill_Rate_Pct" if "Fill_Rate_Pct" in df.columns else "Stock_Level", 0, 100 if "Fill_Rate_Pct" in df.columns else 1_000_000, "Fact_Inventory")

        # Fact_SupplyChain
        if "fact_supplychain" in tables:
            df = tables["fact_supplychain"]
            self.check_required_columns(df, ["Supplier_ID","Warehouse_ID","Delay_Days","Is_On_Time"], "Fact_SupplyChain")
            self.check_range(df, "Delay_Days", 0, 365, "Fact_SupplyChain")
            self.check_range(df, "Defect_Rate_Pct", 0, 100, "Fact_SupplyChain")

        if self.errors:
            print(f"\n  [VALIDATOR] ⚠️  {len(self.errors)} validation error(s) found.")
            return False
        print(f"\n  [VALIDATOR] ✅ All validations passed!")
        return True
