# EBCC Developer Playbook: Step-by-Step Build Guide

This playbook provides detailed notes, logic, and syntax snippets so that any developer can build the **Enterprise Business Command Center (EBCC)** from scratch.

---

## Step 1: Database Architecture (Star Schema)
**Goal:** Design a database optimized for Business Intelligence (BI).
**Concept:** A Star Schema consists of **Fact Tables** (metrics, numbers) surrounded by **Dimension Tables** (descriptions, names).

**1. Create the Schema:**
```sql
CREATE DATABASE IF NOT EXISTS ebcc_db;
USE ebcc_db;
```

**2. Create Dimension Tables (The "Who, What, Where"):**
Dimensions need a Primary Key (`INT AUTO_INCREMENT`).
```sql
CREATE TABLE Dim_Customer (
    Customer_ID INT AUTO_INCREMENT PRIMARY KEY,
    Customer_Name VARCHAR(255) NOT NULL,
    Industry VARCHAR(100),
    Registration_Date DATE
);
```

**3. Create Fact Tables (The "Numbers"):**
Fact tables contain Foreign Keys linking to the Dimensions, and measurable metrics.
```sql
CREATE TABLE Fact_Sales (
    Sales_ID INT AUTO_INCREMENT PRIMARY KEY,
    Customer_ID INT,
    Revenue DECIMAL(15,2),
    Cost DECIMAL(15,2),
    Profit DECIMAL(15,2) GENERATED ALWAYS AS (Revenue - Cost) STORED,
    FOREIGN KEY (Customer_ID) REFERENCES Dim_Customer(Customer_ID)
);
```

---

## Step 2: Synthetic Data Generation (Python)
**Goal:** Create realistic data to populate our database without needing real corporate data.
**Concept:** Use `pandas` and `numpy` to generate random but statistically logical distributions.

**1. Import Libraries:**
```python
import pandas as pd
import numpy as np
import random
```

**2. Generate Dimension Data (e.g., Customers):**
```python
customers = []
for i in range(1, 5001):
    customers.append({
        "Customer_ID": i,
        "Customer_Name": f"Enterprise_{i}",
        "Industry": random.choice(["Tech", "Finance", "Healthcare"])
    })
df_customers = pd.DataFrame(customers)
df_customers.to_csv("dim_customers.csv", index=False)
```

**3. Generate Fact Data (e.g., Sales with realistic logic):**
```python
# Assuming we want 50,000 sales records
sales_data = {
    "Sales_ID": range(1, 50001),
    "Customer_ID": np.random.randint(1, 5000, 50000),
    "Revenue": np.random.uniform(1000, 50000, 50000)
}
df_sales = pd.DataFrame(sales_data)
# Add logic: Cost is usually 60-80% of Revenue
df_sales["Cost"] = df_sales["Revenue"] * np.random.uniform(0.6, 0.8, 50000)
```

---

## Step 3: ETL Pipeline (Extract, Transform, Load)
**Goal:** Clean the raw data and engineer new features for Machine Learning.

**1. Data Cleaning (Handling Nulls & Outliers):**
```python
# Fill missing numerical values with the median
df["Revenue"].fillna(df["Revenue"].median(), inplace=True)

# Cap outliers using the IQR (Interquartile Range) method
Q1 = df["Revenue"].quantile(0.25)
Q3 = df["Revenue"].quantile(0.75)
IQR = Q3 - Q1
upper_bound = Q3 + 1.5 * IQR
df["Revenue"] = np.where(df["Revenue"] > upper_bound, upper_bound, df["Revenue"])
```

**2. Data Transformation (Feature Engineering):**
```python
# Calculate Profit Margin
df["Profit_Margin_Pct"] = (df["Revenue"] - df["Cost"]) / df["Revenue"] * 100
```

---

## Step 4: Machine Learning Models (Scikit-Learn & XGBoost)
**Goal:** Predict future trends and classify risks.

**1. Revenue Forecasting (Regression):**
```python
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score
import xgboost as xgb

# 1. Define Features (X) and Target (y)
X = df[["Quantity", "Discount_Pct", "Region_ID"]]
y = df["Revenue"]

# 2. Split Data (80% train, 20% test)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)

# 3. Train XGBoost Model
model = xgb.XGBRegressor(n_estimators=100, learning_rate=0.1)
model.fit(X_train, y_train)

# 4. Evaluate Model
predictions = model.predict(X_test)
r2 = r2_score(y_test, predictions)
print(f"R-Squared: {r2}") # Closer to 1.0 is better
```

**2. Customer Segmentation (K-Means Clustering):**
```python
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

# Scale features (K-Means is distance-based, so scaling is mandatory)
scaler = StandardScaler()
X_scaled = scaler.fit_transform(df[["Total_Revenue", "Total_Orders"]])

# Train Model with 4 clusters
kmeans = KMeans(n_clusters=4, random_state=42)
df["Segment"] = kmeans.fit_predict(X_scaled)
```

---

## Step 5: Backend API (FastAPI)
**Goal:** Serve the clean data and ML results to the frontend.

**1. Create the API Server:**
```python
from fastapi import FastAPI
import pandas as pd

app = FastAPI()

# Load data into memory once
df_sales = pd.read_csv("fact_sales_clean.csv")

@app.get("/api/sales/kpis")
def get_sales_kpis():
    # Calculate KPIs on the fly
    total_rev = float(df_sales["Revenue"].sum())
    return {"total_revenue": total_rev}
```

**2. Run the server:**
```bash
uvicorn main:app --reload --port 8000
```

---

## Step 6: Frontend Dashboard (React & Recharts)
**Goal:** Visualize the data beautifully.

**1. Setup React:**
```bash
npm create vite@latest frontend -- --template react
cd frontend
npm install recharts react-router-dom
```

**2. Create a KPI Card Component (CSS/Glassmorphism):**
```jsx
// CSS (index.css)
.kpi-card {
  background: rgba(255,255,255,0.05);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255,255,255,0.1);
  padding: 20px;
  border-radius: 12px;
}

// React Component
function KPICard({ title, value }) {
  return (
    <div className="kpi-card">
      <div style={{color: 'gray', fontSize: '12px'}}>{title}</div>
      <div style={{color: 'white', fontSize: '24px', fontWeight: 'bold'}}>{value}</div>
    </div>
  )
}
```

**3. Create a Chart using Recharts:**
```jsx
import { BarChart, Bar, XAxis, Tooltip, ResponsiveContainer } from 'recharts';

const data = [
  { name: 'Jan', revenue: 4000 },
  { name: 'Feb', revenue: 3000 },
];

function RevenueChart() {
  return (
    <ResponsiveContainer width="100%" height={300}>
      <BarChart data={data}>
        <XAxis dataKey="name" stroke="#8884d8" />
        <Tooltip />
        <Bar dataKey="revenue" fill="#00D4FF" radius={[4,4,0,0]} />
      </BarChart>
    </ResponsiveContainer>
  )
}
```

---

## Summary of the Development Flow
If you are building this yourself, follow this exact order:
1. **Database Design (SQL)** -> Figure out what tables you need.
2. **Data Mocking (Python)** -> Write scripts to fill those tables with fake data.
3. **ETL (Python)** -> Write a pipeline that takes the fake data, cleans it, and calculates margins/percentages.
4. **Machine Learning (Python)** -> Use Scikit-Learn to predict future numbers based on the clean data.
5. **Backend (FastAPI)** -> Build endpoints to send the data/predictions to the web.
6. **Frontend (React)** -> Build the UI to fetch from the backend and draw the charts.
