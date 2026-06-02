"""
EBCC - Master ETL Pipeline Orchestrator
Runs: Extract → Clean → Transform → Validate → Load (CSV + MySQL)
"""
import os, sys, json, time
import pandas as pd
import numpy as np
from datetime import datetime

sys.path.insert(0, os.path.dirname(__file__))
from cleaner import DataCleaner
from transformer import DataTransformer
from validator import DataValidator

RAW_DIR     = r"d:\EBCC - Data Analysis\02_data_generation\raw_data"
CLEAN_DIR   = r"d:\EBCC - Data Analysis\03_etl\clean_data"
REPORT_DIR  = r"d:\EBCC - Data Analysis\09_outputs\etl_reports"

os.makedirs(CLEAN_DIR, exist_ok=True)
os.makedirs(REPORT_DIR, exist_ok=True)

# ── MYSQL LOAD (optional) ────────────────────────────────────
def load_to_mysql(df, table_name, engine):
    try:
        df.to_sql(table_name, con=engine, if_exists="append", index=False, chunksize=1000)
        print(f"  [LOAD] ✅ {table_name}: {len(df)} rows → MySQL")
    except Exception as e:
        print(f"  [LOAD] ❌ {table_name}: {e}")

def get_engine():
    """Returns SQLAlchemy engine from .env or defaults."""
    try:
        from dotenv import load_dotenv
        load_dotenv(r"d:\EBCC - Data Analysis\.env")
    except ImportError:
        pass
    host = os.getenv("MYSQL_HOST","localhost")
    port = os.getenv("MYSQL_PORT","3306")
    user = os.getenv("MYSQL_USER","root")
    pwd  = os.getenv("MYSQL_PASSWORD","")
    db   = os.getenv("MYSQL_DB","ebcc_db")
    try:
        from sqlalchemy import create_engine
        url = f"mysql+pymysql://{user}:{pwd}@{host}:{port}/{db}?charset=utf8mb4"
        engine = create_engine(url, pool_pre_ping=True)
        engine.connect()
        print(f"  [LOAD] Connected to MySQL: {host}:{port}/{db}")
        return engine
    except Exception as e:
        print(f"  [LOAD] ⚠️  MySQL not available ({e}). Skipping DB load.")
        return None

# ── PIPELINE ─────────────────────────────────────────────────
def run_etl(load_mysql=False):
    start = time.time()
    print("=" * 60)
    print(" EBCC ETL PIPELINE STARTED")
    print(f" {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)

    cleaner     = DataCleaner(verbose=True)
    transformer = DataTransformer(verbose=True)
    validator   = DataValidator(verbose=True)
    engine      = get_engine() if load_mysql else None

    tables = {}

    # ── EXTRACT ──────────────────────────────────────────────
    print("\n[1/4] EXTRACT")
    file_map = {
        "dim_date":        "dim_date.csv",
        "dim_region":      "dim_region.csv",
        "dim_customer":    "dim_customer.csv",
        "dim_product":     "dim_product.csv",
        "dim_supplier":    "dim_supplier.csv",
        "dim_warehouse":   "dim_warehouse.csv",
        "dim_department":  "dim_department.csv",
        "dim_employee":    "dim_employee.csv",
        "fact_sales":      "fact_sales.csv",
        "fact_inventory":  "fact_inventory.csv",
        "fact_hr":         "fact_hr.csv",
        "fact_supplychain":"fact_supplychain.csv",
    }
    for key, fname in file_map.items():
        path = os.path.join(RAW_DIR, fname)
        if os.path.exists(path):
            tables[key] = pd.read_csv(path)
            print(f"  Loaded {fname}: {tables[key].shape}")
        else:
            print(f"  ⚠️  Not found: {fname}")

    # ── CLEAN ────────────────────────────────────────────────
    print("\n[2/4] CLEAN")
    for key in tables:
        tables[key] = cleaner.clean(tables[key], key)

    # ── TRANSFORM ────────────────────────────────────────────
    print("\n[3/4] TRANSFORM")
    if "fact_sales" in tables:
        tables["fact_sales"] = transformer.transform_sales(tables["fact_sales"])
    if "fact_inventory" in tables:
        tables["fact_inventory"] = transformer.transform_inventory(tables["fact_inventory"])
    if "fact_hr" in tables:
        tables["fact_hr"] = transformer.transform_hr(tables["fact_hr"])
    if "fact_supplychain" in tables:
        tables["fact_supplychain"] = transformer.transform_supplychain(tables["fact_supplychain"])

    # Compute RFM and merge into customer dim
    if "fact_sales" in tables and "dim_date" in tables and "dim_customer" in tables:
        rfm = transformer.compute_rfm(tables["fact_sales"], tables["dim_date"])
        tables["dim_customer"] = tables["dim_customer"].merge(
            rfm[["Customer_ID","Recency","Frequency","Monetary","RFM_Total","RFM_Segment"]],
            on="Customer_ID", how="left"
        )
        print("  [TRANSFORM] RFM merged into Dim_Customer")

    # ── VALIDATE ─────────────────────────────────────────────
    print("\n[4/4] VALIDATE")
    is_valid = validator.validate_all(tables)

    # ── SAVE CLEAN DATA ──────────────────────────────────────
    print("\n[SAVE] Writing clean CSVs...")
    for key, df in tables.items():
        out_path = os.path.join(CLEAN_DIR, f"{key}_clean.csv")
        df.to_csv(out_path, index=False)
        print(f"  Saved: {os.path.basename(out_path)} ({len(df)} rows)")

    # ── LOAD TO MYSQL ─────────────────────────────────────────
    if engine:
        print("\n[MYSQL LOAD]")
        load_order = ["dim_date","dim_region","dim_department","dim_supplier",
                      "dim_warehouse","dim_product","dim_customer","dim_employee",
                      "fact_sales","fact_inventory","fact_hr","fact_supplychain"]
        mysql_map = {
            "dim_date":"Dim_Date","dim_region":"Dim_Region",
            "dim_customer":"Dim_Customer","dim_product":"Dim_Product",
            "dim_supplier":"Dim_Supplier","dim_warehouse":"Dim_Warehouse",
            "dim_department":"Dim_Department","dim_employee":"Dim_Employee",
            "fact_sales":"Fact_Sales","fact_inventory":"Fact_Inventory",
            "fact_hr":"Fact_HR","fact_supplychain":"Fact_SupplyChain",
        }
        for key in load_order:
            if key in tables:
                load_to_mysql(tables[key], mysql_map[key], engine)

    # ── ETL REPORT ───────────────────────────────────────────
    elapsed = round(time.time() - start, 2)
    report = {
        "run_timestamp": datetime.now().isoformat(),
        "elapsed_seconds": elapsed,
        "validation_passed": is_valid,
        "tables": {k: {"rows": len(v), "cols": len(v.columns)} for k,v in tables.items()},
        "cleaner_report": cleaner.report,
        "validation_errors": validator.errors,
    }
    report_path = os.path.join(REPORT_DIR, f"etl_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
    with open(report_path, "w") as f:
        json.dump(report, f, indent=2)

    print(f"\n{'='*60}")
    print(f" ETL PIPELINE COMPLETE — {elapsed}s")
    print(f" Report: {report_path}")
    print(f"{'='*60}")
    return tables

if __name__ == "__main__":
    run_etl(load_mysql=False)
