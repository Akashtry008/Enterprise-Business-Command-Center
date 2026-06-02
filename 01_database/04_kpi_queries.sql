-- ============================================================
-- ENTERPRISE BUSINESS COMMAND CENTER (EBCC)
-- Script 04: Enterprise KPI Queries
-- ============================================================

USE ebcc_db;

-- ════════════════════════════════════════════════════════════
-- MODULE 1: EXECUTIVE DASHBOARD KPIs
-- ════════════════════════════════════════════════════════════

-- Total Revenue, Cost, Profit (All Time)
SELECT
    SUM(Revenue)            AS Total_Revenue,
    SUM(Cost)               AS Total_Cost,
    SUM(Profit)             AS Gross_Profit,
    ROUND(AVG(Profit_Margin_Pct), 2) AS Avg_Profit_Margin_Pct,
    COUNT(DISTINCT Customer_ID) AS Unique_Customers,
    COUNT(Sales_ID)         AS Total_Transactions
FROM Fact_Sales
WHERE Order_Status = 'Completed';

-- Revenue Growth YoY
SELECT
    d.Year,
    SUM(s.Revenue)  AS Annual_Revenue,
    LAG(SUM(s.Revenue)) OVER (ORDER BY d.Year) AS Prev_Year_Revenue,
    ROUND(
        ((SUM(s.Revenue) - LAG(SUM(s.Revenue)) OVER (ORDER BY d.Year))
        / LAG(SUM(s.Revenue)) OVER (ORDER BY d.Year)) * 100
    , 2) AS YoY_Growth_Pct
FROM Fact_Sales s
JOIN Dim_Date d ON s.Date_ID = d.Date_ID
WHERE s.Order_Status = 'Completed'
GROUP BY d.Year
ORDER BY d.Year;

-- ════════════════════════════════════════════════════════════
-- MODULE 2: SALES ANALYTICS
-- ════════════════════════════════════════════════════════════

-- Revenue by Region
SELECT
    r.Continent,
    r.Region_Name,
    SUM(s.Revenue)  AS Total_Revenue,
    SUM(s.Profit)   AS Total_Profit,
    ROUND(AVG(s.Profit_Margin_Pct), 2) AS Avg_Margin
FROM Fact_Sales s
JOIN Dim_Region r ON s.Region_ID = r.Region_ID
WHERE s.Order_Status = 'Completed'
GROUP BY r.Continent, r.Region_Name
ORDER BY Total_Revenue DESC;

-- Top 10 Products by Revenue
SELECT
    p.Product_Name,
    p.Category,
    p.Sub_Category,
    SUM(s.Quantity)     AS Units_Sold,
    SUM(s.Revenue)      AS Total_Revenue,
    SUM(s.Profit)       AS Total_Profit,
    ROUND(AVG(s.Profit_Margin_Pct), 2) AS Avg_Margin
FROM Fact_Sales s
JOIN Dim_Product p ON s.Product_ID = p.Product_ID
WHERE s.Order_Status = 'Completed'
GROUP BY p.Product_ID, p.Product_Name, p.Category, p.Sub_Category
ORDER BY Total_Revenue DESC
LIMIT 10;

-- Monthly Revenue Trend (Last 24 Months)
SELECT
    d.Year,
    d.Month,
    d.Month_Name,
    SUM(s.Revenue)      AS Monthly_Revenue,
    SUM(s.Profit)       AS Monthly_Profit,
    COUNT(s.Sales_ID)   AS Order_Count
FROM Fact_Sales s
JOIN Dim_Date d ON s.Date_ID = d.Date_ID
WHERE s.Order_Status = 'Completed'
GROUP BY d.Year, d.Month, d.Month_Name
ORDER BY d.Year, d.Month;

-- ════════════════════════════════════════════════════════════
-- MODULE 3: CUSTOMER ANALYTICS
-- ════════════════════════════════════════════════════════════

-- RFM Analysis Base Query
SELECT
    c.Customer_ID,
    c.Customer_Name,
    c.Segment,
    c.Country,
    MAX(d.Full_Date)                        AS Last_Purchase_Date,
    DATEDIFF(CURDATE(), MAX(d.Full_Date))   AS Recency_Days,
    COUNT(DISTINCT s.Sales_ID)              AS Frequency,
    SUM(s.Revenue)                          AS Monetary_Value
FROM Fact_Sales s
JOIN Dim_Customer c ON s.Customer_ID = c.Customer_ID
JOIN Dim_Date d ON s.Date_ID = d.Date_ID
WHERE s.Order_Status = 'Completed'
GROUP BY c.Customer_ID, c.Customer_Name, c.Segment, c.Country
ORDER BY Monetary_Value DESC;

-- Customer Lifetime Value by Segment
SELECT
    c.Segment,
    COUNT(DISTINCT c.Customer_ID)   AS Customer_Count,
    ROUND(AVG(c.CLV), 2)            AS Avg_CLV,
    SUM(c.CLV)                      AS Total_CLV,
    ROUND(SUM(s.Revenue), 2)        AS Total_Revenue_Generated
FROM Dim_Customer c
JOIN Fact_Sales s ON c.Customer_ID = s.Customer_ID
WHERE s.Order_Status = 'Completed'
GROUP BY c.Segment
ORDER BY Avg_CLV DESC;

-- ════════════════════════════════════════════════════════════
-- MODULE 4: SUPPLY CHAIN ANALYTICS
-- ════════════════════════════════════════════════════════════

-- Supplier Performance Scorecard
SELECT
    sup.Supplier_Name,
    sup.Country,
    sup.Rating,
    COUNT(sc.Shipment_ID)                       AS Total_Shipments,
    SUM(CASE WHEN sc.Is_On_Time THEN 1 ELSE 0 END) AS On_Time_Deliveries,
    ROUND(
        SUM(CASE WHEN sc.Is_On_Time THEN 1 ELSE 0 END) * 100.0
        / COUNT(sc.Shipment_ID)
    , 2)                                        AS OTD_Rate_Pct,
    ROUND(AVG(sc.Delay_Days), 2)                AS Avg_Delay_Days,
    ROUND(AVG(sc.Defect_Rate_Pct), 2)           AS Avg_Defect_Rate,
    SUM(sc.Total_Cost)                          AS Total_Spend
FROM Fact_SupplyChain sc
JOIN Dim_Supplier sup ON sc.Supplier_ID = sup.Supplier_ID
GROUP BY sup.Supplier_ID, sup.Supplier_Name, sup.Country, sup.Rating
ORDER BY OTD_Rate_Pct DESC;

-- ════════════════════════════════════════════════════════════
-- MODULE 5: INVENTORY ANALYTICS
-- ════════════════════════════════════════════════════════════

-- Inventory Status by Product and Warehouse
SELECT
    p.Product_Name,
    p.Category,
    w.Warehouse_Name,
    w.Country,
    SUM(i.Stock_Level)          AS Total_Stock,
    AVG(i.Reorder_Level)        AS Reorder_Level,
    MAX(i.Inventory_Status)     AS Status,
    SUM(i.Stock_Value)          AS Total_Stock_Value
FROM Fact_Inventory i
JOIN Dim_Product p ON i.Product_ID = p.Product_ID
JOIN Dim_Warehouse w ON i.Warehouse_ID = w.Warehouse_ID
GROUP BY p.Product_ID, p.Product_Name, p.Category, w.Warehouse_ID, w.Warehouse_Name, w.Country
ORDER BY Total_Stock ASC;

-- ════════════════════════════════════════════════════════════
-- MODULE 6: FINANCIAL ANALYTICS
-- ════════════════════════════════════════════════════════════

-- P&L by Quarter
SELECT
    d.Year,
    d.Quarter,
    SUM(s.Revenue)                      AS Gross_Revenue,
    SUM(s.Cost)                         AS COGS,
    SUM(s.Profit)                       AS Gross_Profit,
    ROUND(AVG(s.Profit_Margin_Pct), 2)  AS Gross_Margin_Pct,
    -- EBITDA approximation (Gross Profit - Operating Expenses est at 20%)
    ROUND(SUM(s.Profit) * 0.80, 2)      AS Est_EBITDA
FROM Fact_Sales s
JOIN Dim_Date d ON s.Date_ID = d.Date_ID
WHERE s.Order_Status = 'Completed'
GROUP BY d.Year, d.Quarter
ORDER BY d.Year, d.Quarter;

-- ════════════════════════════════════════════════════════════
-- MODULE 7: HR ANALYTICS
-- ════════════════════════════════════════════════════════════

-- Attrition Rate by Department
SELECT
    dept.Department_Name,
    COUNT(DISTINCT hr.Employee_ID)                          AS Total_Employees,
    SUM(CASE WHEN hr.Attrition_Flag THEN 1 ELSE 0 END)    AS Attritions,
    ROUND(
        SUM(CASE WHEN hr.Attrition_Flag THEN 1 ELSE 0 END) * 100.0
        / COUNT(DISTINCT hr.Employee_ID)
    , 2)                                                    AS Attrition_Rate_Pct,
    ROUND(AVG(hr.Performance_Score), 2)                     AS Avg_Performance_Score,
    ROUND(AVG(hr.Base_Salary), 2)                           AS Avg_Salary,
    ROUND(AVG(hr.Satisfaction_Score), 2)                    AS Avg_Satisfaction
FROM Fact_HR hr
JOIN Dim_Department dept ON hr.Department_ID = dept.Department_ID
GROUP BY dept.Department_ID, dept.Department_Name
ORDER BY Attrition_Rate_Pct DESC;

-- ════════════════════════════════════════════════════════════
-- MODULE 8: RISK INTELLIGENCE
-- ════════════════════════════════════════════════════════════

-- Enterprise Risk Score View
CREATE OR REPLACE VIEW v_enterprise_risk AS
SELECT
    r.Region_Name,
    r.Country,
    -- Financial Risk: Low profit margin
    CASE
        WHEN AVG(s.Profit_Margin_Pct) < 10 THEN 'High'
        WHEN AVG(s.Profit_Margin_Pct) < 20 THEN 'Medium'
        ELSE 'Low'
    END AS Financial_Risk,
    -- Supply Chain Risk: High delay rate
    CASE
        WHEN (SUM(CASE WHEN sc.Is_On_Time = 0 THEN 1 ELSE 0 END) * 100.0 / COUNT(sc.Shipment_ID)) > 30 THEN 'High'
        WHEN (SUM(CASE WHEN sc.Is_On_Time = 0 THEN 1 ELSE 0 END) * 100.0 / COUNT(sc.Shipment_ID)) > 15 THEN 'Medium'
        ELSE 'Low'
    END AS SC_Risk,
    ROUND(AVG(s.Profit_Margin_Pct), 2) AS Avg_Margin,
    COUNT(DISTINCT s.Customer_ID) AS Customer_Count
FROM Dim_Region r
LEFT JOIN Fact_Sales s ON r.Region_ID = s.Region_ID AND s.Order_Status = 'Completed'
LEFT JOIN Fact_SupplyChain sc ON r.Region_ID = sc.Warehouse_ID
GROUP BY r.Region_ID, r.Region_Name, r.Country;

SELECT 'KPI query script loaded successfully.' AS status;
