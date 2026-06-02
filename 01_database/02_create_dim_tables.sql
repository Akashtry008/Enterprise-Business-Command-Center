-- ============================================================
-- ENTERPRISE BUSINESS COMMAND CENTER (EBCC)
-- Script 02: Create Dimension Tables (Star Schema)
-- ============================================================

USE ebcc_db;

-- ─────────────────────────────────────────
-- DIM_DATE
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS Dim_Date (
    Date_ID         INT             PRIMARY KEY,
    Full_Date       DATE            NOT NULL,
    Year            SMALLINT        NOT NULL,
    Quarter         TINYINT         NOT NULL,
    Month           TINYINT         NOT NULL,
    Month_Name      VARCHAR(15)     NOT NULL,
    Week            TINYINT         NOT NULL,
    Day             TINYINT         NOT NULL,
    Day_Name        VARCHAR(15)     NOT NULL,
    Is_Weekend      BOOLEAN         NOT NULL DEFAULT FALSE,
    Fiscal_Year     SMALLINT        NOT NULL,
    Fiscal_Quarter  TINYINT         NOT NULL,
    INDEX idx_date_year (Year),
    INDEX idx_date_month (Month),
    INDEX idx_date_quarter (Quarter)
) ENGINE=InnoDB COMMENT='Date dimension for time-series analysis';

-- ─────────────────────────────────────────
-- DIM_REGION
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS Dim_Region (
    Region_ID       INT             PRIMARY KEY AUTO_INCREMENT,
    Region_Name     VARCHAR(100)    NOT NULL,
    Sub_Region      VARCHAR(100)    NOT NULL,
    Country         VARCHAR(100)    NOT NULL,
    Country_Code    CHAR(3)         NOT NULL,
    Continent       VARCHAR(50)     NOT NULL,
    Currency        VARCHAR(10)     NOT NULL,
    Time_Zone       VARCHAR(50)     NOT NULL,
    INDEX idx_region_country (Country),
    INDEX idx_region_continent (Continent)
) ENGINE=InnoDB COMMENT='Geographic dimension';

-- ─────────────────────────────────────────
-- DIM_CUSTOMER
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS Dim_Customer (
    Customer_ID         INT             PRIMARY KEY AUTO_INCREMENT,
    Customer_Name       VARCHAR(200)    NOT NULL,
    Customer_Type       ENUM('B2B','B2C','Government','Non-Profit') NOT NULL,
    Segment             ENUM('VIP','High Value','Medium Value','At Risk','New') NOT NULL DEFAULT 'New',
    Industry            VARCHAR(100),
    Region_ID           INT,
    Country             VARCHAR(100)    NOT NULL,
    City                VARCHAR(100),
    Email               VARCHAR(200),
    Phone               VARCHAR(30),
    Registration_Date   DATE            NOT NULL,
    CLV                 DECIMAL(15,2)   DEFAULT 0.00,
    RFM_Score           TINYINT,
    Is_Active           BOOLEAN         DEFAULT TRUE,
    FOREIGN KEY (Region_ID) REFERENCES Dim_Region(Region_ID),
    INDEX idx_cust_segment (Segment),
    INDEX idx_cust_region (Region_ID),
    INDEX idx_cust_type (Customer_Type)
) ENGINE=InnoDB COMMENT='Customer dimension with RFM and CLV';

-- ─────────────────────────────────────────
-- DIM_PRODUCT
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS Dim_Product (
    Product_ID          INT             PRIMARY KEY AUTO_INCREMENT,
    Product_Name        VARCHAR(300)    NOT NULL,
    SKU                 VARCHAR(50)     UNIQUE NOT NULL,
    Category            VARCHAR(100)    NOT NULL,
    Sub_Category        VARCHAR(100)    NOT NULL,
    Brand               VARCHAR(100),
    Unit_Price          DECIMAL(12,2)   NOT NULL,
    Unit_Cost           DECIMAL(12,2)   NOT NULL,
    Gross_Margin_Pct    DECIMAL(5,2)    GENERATED ALWAYS AS (((Unit_Price - Unit_Cost) / Unit_Price) * 100) STORED,
    Supplier_Lead_Days  TINYINT         DEFAULT 7,
    Is_Active           BOOLEAN         DEFAULT TRUE,
    INDEX idx_prod_category (Category),
    INDEX idx_prod_subcategory (Sub_Category)
) ENGINE=InnoDB COMMENT='Product dimension with margin calculation';

-- ─────────────────────────────────────────
-- DIM_SUPPLIER
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS Dim_Supplier (
    Supplier_ID         INT             PRIMARY KEY AUTO_INCREMENT,
    Supplier_Name       VARCHAR(200)    NOT NULL,
    Country             VARCHAR(100)    NOT NULL,
    Region_ID           INT,
    Contact_Name        VARCHAR(200),
    Email               VARCHAR(200),
    Phone               VARCHAR(30),
    Rating              DECIMAL(3,1)    DEFAULT 3.0,
    Lead_Time_Days      TINYINT         DEFAULT 14,
    Payment_Terms       VARCHAR(50),
    Is_Preferred        BOOLEAN         DEFAULT FALSE,
    Contract_Start      DATE,
    Contract_End        DATE,
    FOREIGN KEY (Region_ID) REFERENCES Dim_Region(Region_ID),
    INDEX idx_sup_country (Country),
    INDEX idx_sup_rating (Rating)
) ENGINE=InnoDB COMMENT='Supplier dimension';

-- ─────────────────────────────────────────
-- DIM_WAREHOUSE
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS Dim_Warehouse (
    Warehouse_ID        INT             PRIMARY KEY AUTO_INCREMENT,
    Warehouse_Name      VARCHAR(200)    NOT NULL,
    Warehouse_Code      VARCHAR(20)     UNIQUE NOT NULL,
    Region_ID           INT,
    Country             VARCHAR(100)    NOT NULL,
    City                VARCHAR(100)    NOT NULL,
    Capacity_Units      INT             DEFAULT 10000,
    Current_Utilization DECIMAL(5,2)    DEFAULT 0.00,
    Manager_Name        VARCHAR(200),
    Is_Active           BOOLEAN         DEFAULT TRUE,
    FOREIGN KEY (Region_ID) REFERENCES Dim_Region(Region_ID),
    INDEX idx_wh_region (Region_ID)
) ENGINE=InnoDB COMMENT='Warehouse dimension';

-- ─────────────────────────────────────────
-- DIM_DEPARTMENT
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS Dim_Department (
    Department_ID       INT             PRIMARY KEY AUTO_INCREMENT,
    Department_Name     VARCHAR(100)    NOT NULL,
    Division            VARCHAR(100)    NOT NULL,
    Head_Of_Dept        VARCHAR(200),
    Head_Count          SMALLINT        DEFAULT 0,
    Annual_Budget       DECIMAL(15,2)   DEFAULT 0.00,
    Budget_Utilized_Pct DECIMAL(5,2)    DEFAULT 0.00,
    Cost_Center         VARCHAR(20),
    INDEX idx_dept_division (Division)
) ENGINE=InnoDB COMMENT='Department dimension';

-- ─────────────────────────────────────────
-- DIM_EMPLOYEE
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS Dim_Employee (
    Employee_ID         INT             PRIMARY KEY AUTO_INCREMENT,
    Employee_Name       VARCHAR(200)    NOT NULL,
    Gender              ENUM('Male','Female','Non-Binary') NOT NULL,
    Age                 TINYINT         NOT NULL,
    Department_ID       INT,
    Region_ID           INT,
    Job_Title           VARCHAR(200)    NOT NULL,
    Job_Level           ENUM('Junior','Mid','Senior','Lead','Manager','Director','VP','C-Level') NOT NULL,
    Hire_Date           DATE            NOT NULL,
    Termination_Date    DATE,
    Employment_Status   ENUM('Active','Resigned','Terminated','Retired') DEFAULT 'Active',
    Education           ENUM('High School','Bachelor','Master','PhD') NOT NULL,
    Years_At_Company    TINYINT         GENERATED ALWAYS AS (YEAR(IFNULL(Termination_Date, CURDATE())) - YEAR(Hire_Date)) STORED,
    FOREIGN KEY (Department_ID) REFERENCES Dim_Department(Department_ID),
    FOREIGN KEY (Region_ID) REFERENCES Dim_Region(Region_ID),
    INDEX idx_emp_dept (Department_ID),
    INDEX idx_emp_status (Employment_Status),
    INDEX idx_emp_level (Job_Level)
) ENGINE=InnoDB COMMENT='Employee dimension';

SET FOREIGN_KEY_CHECKS = 1;
SELECT 'Dimension tables created successfully.' AS status;
