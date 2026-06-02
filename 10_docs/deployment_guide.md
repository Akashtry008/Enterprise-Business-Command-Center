# EBCC - Deployment Guide

This guide explains how to set up, run, and deploy the Enterprise Business Command Center.

## 1. Prerequisites

- **Python 3.10+**
- **Node.js 18+**
- **MySQL 8.0+** (Optional, for database layer)

## 2. Installation & Setup

1. **Install Python Dependencies**
   ```powershell
   cd "d:\EBCC - Data Analysis\07_backend"
   pip install -r requirements.txt
   ```

2. **Install React Dependencies**
   ```powershell
   cd "d:\EBCC - Data Analysis\08_frontend"
   npm install
   ```

3. **MySQL Setup (Optional)**
   - Create a `.env` file in the root directory:
     ```env
     MYSQL_HOST=localhost
     MYSQL_PORT=3306
     MYSQL_USER=root
     MYSQL_PASSWORD=yourpassword
     MYSQL_DB=ebcc_db
     ```
   - Execute the SQL scripts in `01_database/` using MySQL Workbench or CLI.

## 3. Running the Pipeline (Synthetic Data & ML)

If you want to generate new synthetic data, run the ETL pipeline, and train the ML models:

```powershell
cd "d:\EBCC - Data Analysis"
python run_all.py
```
This script will execute:
1. `02_data_generation/generate_data.py` (Generates 50K+ synthetic records)
2. `03_etl/etl_pipeline.py` (Cleans and transforms data)
3. Analytics modules in `04_analytics/`
4. Machine learning models in `05_ml/`

## 4. Running the Application

### Start the FastAPI Backend
```powershell
cd "d:\EBCC - Data Analysis\07_backend"
uvicorn main:app --reload --port 8000
```
The API docs will be available at `http://localhost:8000/docs`.

### Start the React Frontend
Open a new terminal:
```powershell
cd "d:\EBCC - Data Analysis\08_frontend"
npm run dev
```
The dashboard will be available at `http://localhost:3000`.

## 5. Deployment Notes

- **Backend:** Deploy the FastAPI app using Docker or a service like Render/Heroku. Ensure you configure CORS for your production frontend domain.
- **Frontend:** Build the React app (`npm run build`) and deploy the `dist` folder to Vercel, Netlify, or an S3 bucket. Update the Vite proxy or API base URL in production to point to the deployed backend.
- **Database:** Deploy MySQL to AWS RDS or a similar managed database service. Update the `.env` file on the backend server with the production connection string.
