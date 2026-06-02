# Power BI & Tableau Design Guide

Since Power BI and Tableau dashboards cannot be programmatically generated via code, use this specification guide to recreate the EBCC visuals in those tools using the CSVs from `03_etl/clean_data`.

## 1. Power BI: Executive KPI Dashboard
**Data Sources**: `fact_sales_clean.csv`, `dim_date_clean.csv`, `dim_region_clean.csv`
- **Layout**: Top ribbon for KPIs, left sidebar for filters (Year, Region).
- **Visuals**:
  - **Cards**: Total Revenue, Gross Profit, Profit Margin, YoY Growth.
  - **Line Chart**: Revenue vs Profit by Month (X=Month_Name, Y=Revenue/Profit).
  - **Map Visual**: Revenue by Country (Bubble size = Revenue, Color saturation = Profit Margin).
  - **Decomposition Tree**: Revenue -> Continent -> Region -> Category.

## 2. Power BI: Financial Dashboard
**Data Sources**: `fact_sales_clean.csv`, `dim_product_clean.csv`
- **Layout**: Grid layout.
- **Visuals**:
  - **Waterfall Chart**: Revenue -> COGS -> Gross Profit -> Est. EBITDA.
  - **Matrix Table**: P&L statement by Quarter and Category.
  - **Ribbon Chart**: Top 5 Categories revenue rank over time.

## 3. Tableau: Geographic Sales Story
**Data Sources**: `fact_sales_clean.csv`, `dim_region_clean.csv`, `dim_customer_clean.csv`
- **Story Points**:
  1. **Global View**: Filled map showing total revenue by country.
  2. **Regional Deep Dive**: Bar chart comparing continents, colored by Margin %.
  3. **Customer Density**: Hexbin map of customer locations based on CLV.

## 4. Tableau: Customer Journey Story
**Data Sources**: `dim_customer_clean.csv`, `fact_sales_clean.csv`
- **Visuals**:
  - **Scatter Plot**: RFM Analysis (X=Recency, Y=Monetary, Color=Segment).
  - **Donut Chart**: Customer Segment distribution (VIP, High Value, Medium, At Risk).
  - **Cohort Analysis (Heatmap)**: Retention matrix showing repeat purchase behavior by registration year.

## Data Import Instructions
1. Open Power BI Desktop / Tableau Desktop.
2. Connect to Folder -> Point to `d:\EBCC - Data Analysis\03_etl\clean_data`.
3. Load the relevant Fact and Dimension tables.
4. Establish relationships in the Data Model view using the `_ID` columns (Star Schema setup).
