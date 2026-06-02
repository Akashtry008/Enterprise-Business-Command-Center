-- ============================================================
-- ENTERPRISE BUSINESS COMMAND CENTER (EBCC)
-- Script 03: Create Fact Tables (Star Schema)
-- ============================================================

USE ebcc_db;

SET FOREIGN_KEY_CHECKS = 0;

-- ─────────────────────────────────────────
-- FACT_SALES
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS Fact_Sales (
    Sales_ID            BIGINT          PRIMARY KEY AUTO_INCREMENT,
    Date_ID             INT             NOT NULL,
    Customer_ID         INT             NOT NULL,
    Product_ID          INT             NOT NULL,
    Region_ID           INT             NOT NULL,
    Warehouse_ID        INT,
    Quantity            INT             NOT NULL DEFAULT 1,
    Unit_Price          DECIMAL(12,2)   NOT NULL,
    Discount_Pct        DECIMAL(5,2)    DEFAULT 0.00,
    Revenue             DECIMAL(15,2)   NOT NULL,
    Cost                DECIMAL(15,2)   NOT NULL,
    Profit              DECIMAL(15,2)   GENERATED ALWAYS AS (Revenue - Cost) STORED,
    Profit_Margin_Pct   DECIMAL(5,2)    GENERATED ALWAYS AS (((Revenue - Cost) / Revenue) * 100) STORED,
    Sales_Channel       ENUM('Online','In-Store','Wholesale','Direct','Partner') NOT NULL,
    Order_Status        ENUM('Completed','Pending','Cancelled','Returned') DEFAULT 'Completed',
    FOREIGN KEY (Date_ID)       REFERENCES Dim_Date(Date_ID),
    FOREIGN KEY (Customer_ID)   REFERENCES Dim_Customer(Customer_ID),
    FOREIGN KEY (Product_ID)    REFERENCES Dim_Product(Product_ID),
    FOREIGN KEY (Region_ID)     REFERENCES Dim_Region(Region_ID),
    FOREIGN KEY (Warehouse_ID)  REFERENCES Dim_Warehouse(Warehouse_ID),
    INDEX idx_sales_date (Date_ID),
    INDEX idx_sales_customer (Customer_ID),
    INDEX idx_sales_product (Product_ID),
    INDEX idx_sales_region (Region_ID),
    INDEX idx_sales_channel (Sales_Channel),
    INDEX idx_sales_status (Order_Status)
) ENGINE=InnoDB COMMENT='Central sales fact table';

-- ─────────────────────────────────────────
-- FACT_INVENTORY
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS Fact_Inventory (
    Inventory_ID        BIGINT          PRIMARY KEY AUTO_INCREMENT,
    Date_ID             INT             NOT NULL,
    Product_ID          INT             NOT NULL,
    Warehouse_ID        INT             NOT NULL,
    Stock_Level         INT             NOT NULL DEFAULT 0,
    Reorder_Level       INT             NOT NULL DEFAULT 100,
    Max_Stock_Level     INT             DEFAULT 5000,
    Units_Received      INT             DEFAULT 0,
    Units_Dispatched    INT             DEFAULT 0,
    Damaged_Units       INT             DEFAULT 0,
    Stock_Value         DECIMAL(15,2)   DEFAULT 0.00,
    Inventory_Status    ENUM('In Stock','Low Stock','Out of Stock','Overstock','Dead Stock') NOT NULL,
    Days_On_Hand        SMALLINT        DEFAULT 0,
    FOREIGN KEY (Date_ID)       REFERENCES Dim_Date(Date_ID),
    FOREIGN KEY (Product_ID)    REFERENCES Dim_Product(Product_ID),
    FOREIGN KEY (Warehouse_ID)  REFERENCES Dim_Warehouse(Warehouse_ID),
    INDEX idx_inv_date (Date_ID),
    INDEX idx_inv_product (Product_ID),
    INDEX idx_inv_warehouse (Warehouse_ID),
    INDEX idx_inv_status (Inventory_Status)
) ENGINE=InnoDB COMMENT='Inventory fact table';

-- ─────────────────────────────────────────
-- FACT_HR
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS Fact_HR (
    HR_Record_ID        BIGINT          PRIMARY KEY AUTO_INCREMENT,
    Date_ID             INT             NOT NULL,
    Employee_ID         INT             NOT NULL,
    Department_ID       INT             NOT NULL,
    Base_Salary         DECIMAL(12,2)   NOT NULL,
    Bonus               DECIMAL(10,2)   DEFAULT 0.00,
    Total_Compensation  DECIMAL(12,2)   GENERATED ALWAYS AS (Base_Salary + Bonus) STORED,
    Performance_Score   DECIMAL(4,2)    NOT NULL COMMENT '1.0 to 5.0 scale',
    Training_Hours      SMALLINT        DEFAULT 0,
    Overtime_Hours      SMALLINT        DEFAULT 0,
    Attendance_Pct      DECIMAL(5,2)    DEFAULT 100.00,
    Satisfaction_Score  DECIMAL(3,1)    COMMENT '1.0 to 5.0',
    Attrition_Flag      BOOLEAN         DEFAULT FALSE,
    Attrition_Reason    VARCHAR(100),
    FOREIGN KEY (Date_ID)       REFERENCES Dim_Date(Date_ID),
    FOREIGN KEY (Employee_ID)   REFERENCES Dim_Employee(Employee_ID),
    FOREIGN KEY (Department_ID) REFERENCES Dim_Department(Department_ID),
    INDEX idx_hr_date (Date_ID),
    INDEX idx_hr_employee (Employee_ID),
    INDEX idx_hr_dept (Department_ID),
    INDEX idx_hr_attrition (Attrition_Flag),
    INDEX idx_hr_performance (Performance_Score)
) ENGINE=InnoDB COMMENT='HR metrics fact table';

-- ─────────────────────────────────────────
-- FACT_SUPPLYCHAIN
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS Fact_SupplyChain (
    Shipment_ID         BIGINT          PRIMARY KEY AUTO_INCREMENT,
    Date_ID             INT             NOT NULL,
    Supplier_ID         INT             NOT NULL,
    Warehouse_ID        INT             NOT NULL,
    Product_ID          INT             NOT NULL,
    Order_Date_ID       INT             NOT NULL,
    Expected_Date_ID    INT             NOT NULL,
    Actual_Date_ID      INT,
    Quantity_Ordered    INT             NOT NULL,
    Quantity_Received   INT             DEFAULT 0,
    Unit_Cost           DECIMAL(12,2)   NOT NULL,
    Total_Cost          DECIMAL(15,2)   NOT NULL,
    Delivery_Time_Days  SMALLINT        DEFAULT 0,
    Delay_Days          SMALLINT        DEFAULT 0,
    Is_On_Time          BOOLEAN         DEFAULT TRUE,
    Defect_Units        INT             DEFAULT 0,
    Defect_Rate_Pct     DECIMAL(5,2)    DEFAULT 0.00,
    Shipment_Status     ENUM('Pending','In Transit','Delivered','Delayed','Cancelled') NOT NULL,
    Transport_Mode      ENUM('Air','Sea','Road','Rail','Multi-Modal') NOT NULL,
    FOREIGN KEY (Date_ID)           REFERENCES Dim_Date(Date_ID),
    FOREIGN KEY (Supplier_ID)       REFERENCES Dim_Supplier(Supplier_ID),
    FOREIGN KEY (Warehouse_ID)      REFERENCES Dim_Warehouse(Warehouse_ID),
    FOREIGN KEY (Product_ID)        REFERENCES Dim_Product(Product_ID),
    INDEX idx_sc_date (Date_ID),
    INDEX idx_sc_supplier (Supplier_ID),
    INDEX idx_sc_warehouse (Warehouse_ID),
    INDEX idx_sc_status (Shipment_Status),
    INDEX idx_sc_delay (Delay_Days)
) ENGINE=InnoDB COMMENT='Supply chain fact table';

SET FOREIGN_KEY_CHECKS = 1;
SELECT 'Fact tables created successfully.' AS status;
