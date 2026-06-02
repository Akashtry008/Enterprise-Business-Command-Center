import os, sys, subprocess

def run_script(path, desc):
    print(f"\n{'='*60}")
    print(f">> RUNNING: {desc}")
    print(f"  {path}")
    print(f"{'='*60}")
    result = subprocess.run([sys.executable, path], cwd=os.path.dirname(path))
    if result.returncode != 0:
        print(f"❌ Failed executing {desc}")
        sys.exit(1)

def main():
    base = r"d:\EBCC - Data Analysis"
    
    # 1. Data Generation
    run_script(rf"{base}\02_data_generation\generate_data.py", "Synthetic Data Generation")
    
    # 2. ETL
    run_script(rf"{base}\03_etl\etl_pipeline.py", "ETL Pipeline")
    
    # 3. Analytics
    run_script(rf"{base}\04_analytics\executive_kpis.py", "Analytics: Executive KPIs")
    run_script(rf"{base}\04_analytics\sales_analytics.py", "Analytics: Sales")
    run_script(rf"{base}\04_analytics\customer_analytics.py", "Analytics: Customers")
    run_script(rf"{base}\04_analytics\modules_4_to_8.py", "Analytics: Modules 4-8")
    
    # 4. Machine Learning
    run_script(rf"{base}\05_ml\revenue_forecasting.py", "ML: Revenue Forecasting")
    run_script(rf"{base}\05_ml\demand_forecasting.py", "ML: Demand Forecasting")
    run_script(rf"{base}\05_ml\classification_models.py", "ML: Classification & Clustering")
    
    print("\n✅ Full pipeline execution complete!")
    print("To start the app:")
    print("  1. Terminal 1: cd 07_backend && uvicorn main:app --reload")
    print("  2. Terminal 2: cd 08_frontend && npm run dev")

if __name__ == "__main__":
    main()
