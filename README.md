# Enterprise Business Command Center (EBCC)

A portfolio-quality, enterprise-grade analytics platform designed for multinational corporations. EBCC integrates 10 distinct analytical modules ranging from Executive KPIs to Machine Learning-driven Predictive Analytics, powered by a Python ETL pipeline, a FastAPI backend, and a modern React frontend.

## 🌟 Key Features

- **10 Analytical Modules**: Executive, Sales, Customers, Supply Chain, Inventory, Financial, HR, Risk, Predictive, and AI Insights.
- **Enterprise Scale**: Synthetic data generator capable of producing 50,000+ realistic business transactions.
- **Star Schema Database**: Optimized MySQL database design for BI querying.
- **Automated ETL Pipeline**: Python-based extraction, cleaning, transformation (RFM, margins), validation, and loading.
- **Machine Learning Integration**: Random Forest, XGBoost, and K-Means for forecasting, classification, and segmentation.
- **Modern UI/UX**: Dark glassmorphism theme built with React and Recharts.
- **AI Recommendation Engine**: Rule-based and ML-driven insights feed.

## 📂 Project Structure

- `01_database/`: MySQL schema, dimension/fact tables, and KPI queries.
- `02_data_generation/`: Synthetic enterprise data generator.
- `03_etl/`: Data cleaning, transformation, and validation pipeline.
- `04_analytics/`: Python scripts to compute KPIs for each module.
- `05_ml/`: Machine learning models (Scikit-Learn, XGBoost).
- `07_backend/`: FastAPI application serving the computed metrics.
- `08_frontend/`: React dashboard application.
- `09_outputs/`: Generated JSON reports, ML metrics, and CSVs.
- `10_docs/`: Business case study, presentation outline, and deployment guide.

## 🚀 Quickstart

For full setup instructions, please see `10_docs/deployment_guide.md`.

To run the complete data pipeline (Generation -> ETL -> Analytics -> ML):
```powershell
python run_all.py
```

To run the backend:
```powershell
cd 07_backend
pip install -r requirements.txt
uvicorn main:app --reload
```

To run the frontend:
```powershell
cd 08_frontend
npm install
npm run dev
```

## 🛠️ Technology Stack

- **Data Engineering**: Python, Pandas, NumPy
- **Database**: MySQL, SQLAlchemy
- **Machine Learning**: Scikit-Learn, XGBoost
- **Backend**: FastAPI, Uvicorn
- **Frontend**: React, Vite, Recharts, React Router
