"""
EBCC - Synthetic Enterprise Data Generator
Generates 50,000+ records across all dimensions and fact tables.
"""
import pandas as pd
import numpy as np
from datetime import date, timedelta
import random
import os

random.seed(42)
np.random.seed(42)

OUT = r"d:\EBCC - Data Analysis\02_data_generation\raw_data"
os.makedirs(OUT, exist_ok=True)

# ── REFERENCE DATA ──────────────────────────────────────────
REGIONS = [
    ("North America","USA East","United States","USA","Americas","USD","America/New_York"),
    ("North America","USA West","United States","USA","Americas","USD","America/Los_Angeles"),
    ("North America","Canada","Canada","CAN","Americas","CAD","America/Toronto"),
    ("North America","Mexico","Mexico","MEX","Americas","MXN","America/Mexico_City"),
    ("Europe","Western Europe","United Kingdom","GBR","Europe","GBP","Europe/London"),
    ("Europe","Western Europe","Germany","DEU","Europe","EUR","Europe/Berlin"),
    ("Europe","Western Europe","France","FRA","Europe","EUR","Europe/Paris"),
    ("Europe","Southern Europe","Italy","ITA","Europe","EUR","Europe/Rome"),
    ("Europe","Northern Europe","Netherlands","NLD","Europe","EUR","Europe/Amsterdam"),
    ("Europe","Eastern Europe","Poland","POL","Europe","PLN","Europe/Warsaw"),
    ("Asia Pacific","East Asia","Japan","JPN","Asia Pacific","JPY","Asia/Tokyo"),
    ("Asia Pacific","East Asia","China","CHN","Asia Pacific","CNY","Asia/Shanghai"),
    ("Asia Pacific","South Asia","India","IND","Asia Pacific","INR","Asia/Kolkata"),
    ("Asia Pacific","Southeast Asia","Singapore","SGP","Asia Pacific","SGD","Asia/Singapore"),
    ("Asia Pacific","Southeast Asia","Australia","AUS","Asia Pacific","AUD","Australia/Sydney"),
    ("Middle East","Gulf","UAE","ARE","Middle East","AED","Asia/Dubai"),
    ("Middle East","Gulf","Saudi Arabia","SAU","Middle East","SAR","Asia/Riyadh"),
    ("Middle East","Levant","Israel","ISR","Middle East","ILS","Asia/Jerusalem"),
    ("Africa","North Africa","Egypt","EGY","Africa","EGP","Africa/Cairo"),
    ("Africa","West Africa","Nigeria","NGA","Africa","NGN","Africa/Lagos"),
    ("Africa","East Africa","Kenya","KEN","Africa","KES","Africa/Nairobi"),
    ("Africa","South Africa","South Africa","ZAF","Africa","ZAR","Africa/Johannesburg"),
    ("Latin America","South America","Brazil","BRA","Latin America","BRL","America/Sao_Paulo"),
    ("Latin America","South America","Argentina","ARG","Latin America","ARS","America/Argentina/Buenos_Aires"),
    ("Latin America","South America","Colombia","COL","Latin America","COP","America/Bogota"),
    ("Latin America","Central America","Chile","CHL","Latin America","CLP","America/Santiago"),
]

CATEGORIES = {
    "Electronics":      ["Laptops","Tablets","Smartphones","Monitors","Printers","Networking","Accessories"],
    "Software":         ["ERP Systems","CRM Software","Analytics Tools","Security Suite","Cloud Licenses"],
    "Industrial":       ["Machinery","Safety Equipment","Tools","Sensors","Automation Components"],
    "Office Supplies":  ["Furniture","Stationery","Printing","Storage","Ergonomics"],
    "Healthcare":       ["Medical Devices","Diagnostics","PPE","Pharmaceuticals","Lab Equipment"],
    "Logistics":        ["Packaging","Pallets","Labels","Tracking Devices","Containers"],
    "Energy":           ["Solar Panels","Batteries","UPS Systems","Generators","Smart Meters"],
    "Food & Beverage":  ["Processed Foods","Beverages","Snacks","Dairy","Grains"],
    "Apparel":          ["Corporate Wear","Safety Wear","Footwear","Accessories","Uniforms"],
    "Chemicals":        ["Cleaning Agents","Industrial Chemicals","Adhesives","Lubricants","Coatings"],
}

DEPARTMENTS = [
    ("Sales","Revenue"),("Marketing","Revenue"),("Finance","Operations"),
    ("Human Resources","Operations"),("IT","Technology"),("Operations","Operations"),
    ("Supply Chain","Operations"),("Customer Success","Revenue"),("Legal","Support"),
    ("R&D","Technology"),("Executive","Leadership"),("Procurement","Operations"),
    ("Compliance","Support"),("Business Development","Revenue"),("Analytics","Technology"),
]

JOB_TITLES = {
    "Junior":    ["Analyst","Coordinator","Associate","Specialist","Assistant"],
    "Mid":       ["Senior Analyst","Manager","Consultant","Engineer","Lead"],
    "Senior":    ["Senior Manager","Principal","Architect","Director","Head"],
    "Manager":   ["Department Manager","Regional Manager","Country Manager"],
    "Director":  ["Director","Senior Director","VP"],
    "VP":        ["Vice President","SVP","EVP"],
    "C-Level":   ["CEO","CFO","COO","CTO","CHRO","CMO"],
}

SUPPLIERS = [
    ("GlobalTech Supply","Germany","Europe"),
    ("Pacific Rim Sources","China","Asia Pacific"),
    ("AmeriSupply Corp","United States","Americas"),
    ("Gulf Trade Partners","UAE","Middle East"),
    ("AfriCom Supply","South Africa","Africa"),
    ("LatAm Distributors","Brazil","Latin America"),
    ("Nordic Supply Co","Netherlands","Europe"),
    ("Asian Manufacturing Hub","India","Asia Pacific"),
    ("Trans-Atlantic Goods","United Kingdom","Europe"),
    ("Midwest Industrial","United States","Americas"),
    ("Southeast Asia Exports","Singapore","Asia Pacific"),
    ("Eastern European Goods","Poland","Europe"),
    ("Japan Precision Parts","Japan","Asia Pacific"),
    ("Saudi Components Ltd","Saudi Arabia","Middle East"),
    ("Nigeria Resources","Nigeria","Africa"),
]

WAREHOUSES = [
    ("New York Distribution Center","NYC-01","United States",1),
    ("Los Angeles Fulfillment Hub","LAX-01","United States",1),
    ("Toronto Logistics Center","YYZ-01","Canada",3),
    ("London Distribution Hub","LHR-01","United Kingdom",5),
    ("Frankfurt Central Warehouse","FRA-01","Germany",6),
    ("Paris Fulfillment Center","CDG-01","France",7),
    ("Tokyo Distribution Hub","NRT-01","Japan",11),
    ("Shanghai Central Depot","PVG-01","China",12),
    ("Singapore Regional Hub","SIN-01","Singapore",14),
    ("Sydney Pacific Center","SYD-01","Australia",15),
    ("Dubai Global Hub","DXB-01","UAE",16),
    ("São Paulo Latin Center","GRU-01","Brazil",23),
    ("Johannesburg African Hub","JNB-01","South Africa",22),
    ("Mumbai South Asia Hub","BOM-01","India",13),
    ("Cairo Middle East Center","CAI-01","Egypt",19),
]

# ── GENERATE DIMENSION DATA ──────────────────────────────────
print("Generating dimension tables...")

# Dim_Region
df_region = pd.DataFrame(REGIONS, columns=[
    "Region_Name","Sub_Region","Country","Country_Code","Continent","Currency","Time_Zone"])
df_region.index += 1
df_region.index.name = "Region_ID"
df_region.to_csv(f"{OUT}/dim_region.csv")
print(f"  Regions: {len(df_region)}")

# Dim_Department
rows = []
for i,(name,div) in enumerate(DEPARTMENTS,1):
    rows.append({
        "Department_ID": i,
        "Department_Name": name,
        "Division": div,
        "Head_Of_Dept": f"{random.choice(['Dr.','Mr.','Ms.'])} {random.choice(['Smith','Johnson','Chen','Patel','Mueller','Santos'])}",
        "Head_Count": random.randint(20,200),
        "Annual_Budget": round(random.uniform(500000,5000000),2),
        "Budget_Utilized_Pct": round(random.uniform(60,95),2),
        "Cost_Center": f"CC-{1000+i}",
    })
df_dept = pd.DataFrame(rows)
df_dept.to_csv(f"{OUT}/dim_department.csv", index=False)
print(f"  Departments: {len(df_dept)}")

# Dim_Date (2019-01-01 to 2024-12-31)
dates = []
d = date(2019,1,1)
did = 1
while d <= date(2024,12,31):
    fy = d.year if d.month >= 4 else d.year - 1
    fq = ((d.month - 4) % 12) // 3 + 1
    dates.append({
        "Date_ID": did,
        "Full_Date": d.isoformat(),
        "Year": d.year, "Quarter": (d.month-1)//3+1,
        "Month": d.month, "Month_Name": d.strftime("%B"),
        "Week": d.isocalendar()[1], "Day": d.day,
        "Day_Name": d.strftime("%A"),
        "Is_Weekend": d.weekday() >= 5,
        "Fiscal_Year": fy, "Fiscal_Quarter": fq
    })
    d += timedelta(1); did += 1
df_date = pd.DataFrame(dates)
df_date.to_csv(f"{OUT}/dim_date.csv", index=False)
print(f"  Dates: {len(df_date)}")

# Dim_Supplier
sup_rows = []
for i,(name,country,region_area) in enumerate(SUPPLIERS,1):
    ridx = next((j+1 for j,(rn,*_) in enumerate(REGIONS) if country in rn or _ and country == _[1]), 1)
    sup_rows.append({
        "Supplier_ID": i,"Supplier_Name": name,"Country": country,
        "Region_ID": ridx,
        "Contact_Name": f"{random.choice(['James','Mei','Aisha','Carlos','Petra'])} {random.choice(['Wong','Mueller','Santos','Patel','Brown'])}",
        "Email": f"procurement@{name.lower().replace(' ','-')}.com",
        "Phone": f"+{random.randint(1,99)}-{random.randint(100,999)}-{random.randint(1000000,9999999)}",
        "Rating": round(random.uniform(2.5,5.0),1),
        "Lead_Time_Days": random.randint(3,30),
        "Payment_Terms": random.choice(["Net 30","Net 60","Net 90","2/10 Net 30"]),
        "Is_Preferred": random.random() > 0.5,
        "Contract_Start": (date(2018,1,1)+timedelta(days=random.randint(0,365))).isoformat(),
        "Contract_End": (date(2026,1,1)+timedelta(days=random.randint(0,730))).isoformat(),
    })
df_sup = pd.DataFrame(sup_rows)
df_sup.to_csv(f"{OUT}/dim_supplier.csv", index=False)
print(f"  Suppliers: {len(df_sup)}")

# Dim_Warehouse
wh_rows = []
for i,(name,code,country,rid) in enumerate(WAREHOUSES,1):
    cap = random.randint(5000,50000)
    wh_rows.append({
        "Warehouse_ID": i,"Warehouse_Name": name,"Warehouse_Code": code,
        "Region_ID": rid,"Country": country,
        "City": name.split()[0],
        "Capacity_Units": cap,
        "Current_Utilization": round(random.uniform(40,90),2),
        "Manager_Name": f"{random.choice(['Alex','Maria','Chen','Ahmed','Priya'])} {random.choice(['Taylor','Rossi','Zhang','Al-Farsi','Kumar'])}",
        "Is_Active": True,
    })
df_wh = pd.DataFrame(wh_rows)
df_wh.to_csv(f"{OUT}/dim_warehouse.csv", index=False)
print(f"  Warehouses: {len(df_wh)}")

# Dim_Product (200 products)
prod_rows = []
pid = 1
for cat, subs in CATEGORIES.items():
    for sub in subs:
        n_prod = random.randint(2,5)
        for k in range(n_prod):
            up = round(random.uniform(50,5000),2)
            uc = round(up * random.uniform(0.4,0.75),2)
            prod_rows.append({
                "Product_ID": pid,
                "Product_Name": f"{sub} Model {chr(65+k)}-{random.randint(100,999)}",
                "SKU": f"SKU-{pid:05d}",
                "Category": cat,"Sub_Category": sub,
                "Brand": random.choice(["Nexus","CoreTech","GlobalPro","PrimeLine","Apex","Vantage"]),
                "Unit_Price": up,"Unit_Cost": uc,
                "Supplier_Lead_Days": random.randint(3,21),
                "Is_Active": random.random() > 0.05,
            })
            pid += 1
df_prod = pd.DataFrame(prod_rows)
df_prod.to_csv(f"{OUT}/dim_product.csv", index=False)
print(f"  Products: {len(df_prod)}")

# Dim_Customer (5,000 customers)
first_names = ["James","Maria","Chen","Ahmed","Priya","Carlos","Aisha","Olga","Kenji","Fatima",
               "Luca","Amara","Igor","Sofia","Ravi","Emma","Yuki","Omar","Anna","Tariq"]
last_names  = ["Smith","Müller","Zhang","Al-Farsi","Patel","Santos","Johnson","Ivanova","Tanaka",
               "Okonkwo","Rossi","Diallo","Kowalski","García","Kumar","Brown","Nakamura","Hassan"]
cust_rows = []
for i in range(1,5001):
    rid = random.randint(1,len(REGIONS))
    reg = REGIONS[rid-1]
    reg_date = date(2019,1,1) + timedelta(days=random.randint(0,365*4))
    clv = round(random.uniform(500,250000),2)
    seg = ("VIP" if clv>150000 else "High Value" if clv>50000
           else "Medium Value" if clv>10000 else "At Risk" if clv<2000 else "New")
    cust_rows.append({
        "Customer_ID": i,
        "Customer_Name": f"{random.choice(first_names)} {random.choice(last_names)} {'& Co.' if random.random()>0.6 else 'Ltd' if random.random()>0.5 else 'Inc.'}",
        "Customer_Type": random.choice(["B2B","B2B","B2C","Government","Non-Profit"]),
        "Segment": seg,
        "Industry": random.choice(["Manufacturing","Retail","Healthcare","Finance","Technology","Government","Energy","Logistics"]),
        "Region_ID": rid,"Country": reg[2],"City": f"City-{random.randint(1,50)}",
        "Email": f"contact{i}@enterprise{i}.com",
        "Phone": f"+{random.randint(1,99)}-{random.randint(1000000,9999999)}",
        "Registration_Date": reg_date.isoformat(),
        "CLV": clv,"RFM_Score": random.randint(1,15),
        "Is_Active": random.random() > 0.1,
    })
df_cust = pd.DataFrame(cust_rows)
df_cust.to_csv(f"{OUT}/dim_customer.csv", index=False)
print(f"  Customers: {len(df_cust)}")

# Dim_Employee (3,000 employees)
emp_rows = []
levels = ["Junior","Junior","Mid","Mid","Senior","Manager","Director","VP","C-Level"]
edu    = ["Bachelor","Bachelor","Bachelor","Master","Master","PhD","High School"]
for i in range(1,3001):
    did = random.randint(1,len(DEPARTMENTS))
    rid = random.randint(1,len(REGIONS))
    level = random.choice(levels)
    hire  = date(2015,1,1) + timedelta(days=random.randint(0,365*8))
    status = "Active"
    term   = None
    if random.random() < 0.17:
        status = random.choice(["Resigned","Terminated"])
        term = (hire + timedelta(days=random.randint(180,1800))).isoformat()
    emp_rows.append({
        "Employee_ID": i,
        "Employee_Name": f"{random.choice(first_names)} {random.choice(last_names)}",
        "Gender": random.choice(["Male","Male","Female","Female","Non-Binary"]),
        "Age": random.randint(22,62),
        "Department_ID": did,"Region_ID": rid,
        "Job_Title": f"{random.choice(JOB_TITLES.get(level,['Specialist']))} - {DEPARTMENTS[did-1][0]}",
        "Job_Level": level,
        "Hire_Date": hire.isoformat(),
        "Termination_Date": term,
        "Employment_Status": status,
        "Education": random.choice(edu),
    })
df_emp = pd.DataFrame(emp_rows)
df_emp.to_csv(f"{OUT}/dim_employee.csv", index=False)
print(f"  Employees: {len(df_emp)}")

# ── GENERATE FACT DATA ───────────────────────────────────────
print("\nGenerating fact tables...")

date_ids = df_date["Date_ID"].tolist()
date_lookup = dict(zip(df_date["Date_ID"], pd.to_datetime(df_date["Full_Date"])))
# Filter date_ids to 2020-2024 for transactions
date_ids_tx = df_date[df_date["Year"].between(2020,2024)]["Date_ID"].tolist()

# Fact_Sales (55,000 rows)
sale_rows = []
channels = ["Online","In-Store","Wholesale","Direct","Partner"]
statuses = ["Completed","Completed","Completed","Completed","Pending","Cancelled","Returned"]
for i in range(1,55001):
    cid  = random.randint(1,5000)
    pid  = random.randint(1,len(df_prod))
    rid  = df_cust.loc[df_cust["Customer_ID"]==cid,"Region_ID"].values[0]
    wid  = random.randint(1,len(WAREHOUSES))
    did  = random.choice(date_ids_tx)
    prod = df_prod[df_prod["Product_ID"]==pid].iloc[0]
    qty  = random.randint(1,50)
    disc = round(random.choice([0,0,0,5,10,15,20]),2)
    up   = float(prod["Unit_Price"])
    uc   = float(prod["Unit_Cost"])
    rev  = round(qty * up * (1 - disc/100), 2)
    cost = round(qty * uc, 2)
    sale_rows.append({
        "Sales_ID": i,"Date_ID": did,"Customer_ID": cid,
        "Product_ID": pid,"Region_ID": rid,"Warehouse_ID": wid,
        "Quantity": qty,"Unit_Price": up,"Discount_Pct": disc,
        "Revenue": rev,"Cost": cost,
        "Sales_Channel": random.choice(channels),
        "Order_Status": random.choice(statuses),
    })
df_sales = pd.DataFrame(sale_rows)
df_sales.to_csv(f"{OUT}/fact_sales.csv", index=False)
print(f"  Sales rows: {len(df_sales)}")

# Fact_Inventory (monthly snapshots per product/warehouse 2020-2024)
inv_rows = []
iid = 1
monthly_dates = df_date[df_date["Day"]==1][df_date["Year"].between(2020,2024)]["Date_ID"].tolist()
for did in monthly_dates:
    for pid in random.sample(df_prod["Product_ID"].tolist(), min(40, len(df_prod))):
        wid   = random.randint(1,len(WAREHOUSES))
        stock = random.randint(0,5000)
        reord = random.randint(100,500)
        mstk  = 5000
        prod_cost = float(df_prod[df_prod["Product_ID"]==pid]["Unit_Cost"].values[0])
        status = ("Out of Stock" if stock==0 else "Low Stock" if stock<reord
                  else "Overstock" if stock>mstk*0.85 else
                  "Dead Stock" if stock>mstk*0.9 and random.random()<0.1 else "In Stock")
        inv_rows.append({
            "Inventory_ID": iid,"Date_ID": did,"Product_ID": pid,"Warehouse_ID": wid,
            "Stock_Level": stock,"Reorder_Level": reord,"Max_Stock_Level": mstk,
            "Units_Received": random.randint(0,500),
            "Units_Dispatched": random.randint(0,400),
            "Damaged_Units": random.randint(0,20),
            "Stock_Value": round(stock * prod_cost, 2),
            "Inventory_Status": status,
            "Days_On_Hand": random.randint(0,180),
        })
        iid += 1
df_inv = pd.DataFrame(inv_rows)
df_inv.to_csv(f"{OUT}/fact_inventory.csv", index=False)
print(f"  Inventory rows: {len(df_inv)}")

# Fact_HR (annual records per employee 2020-2024)
hr_rows = []
hid = 1
yearly_dates = df_date[df_date["Month"]==12][df_date["Day"]==31][df_date["Year"].between(2020,2024)]["Date_ID"].tolist()
if not yearly_dates:
    yearly_dates = df_date[df_date["Month"]==12][df_date["Year"].between(2020,2024)]["Date_ID"].tolist()[:5]
for did in yearly_dates:
    yr = df_date[df_date["Date_ID"]==did]["Year"].values[0]
    for emp in emp_rows:
        eid  = emp["Employee_ID"]
        dept = emp["Department_ID"]
        level_map = {"Junior":0.5,"Mid":0.75,"Senior":1.0,"Manager":1.3,"Director":1.7,"VP":2.2,"C-Level":4.0}
        base_mult = level_map.get(emp["Job_Level"],1.0)
        salary = round(random.uniform(30000,50000) * base_mult, 2)
        perf   = round(random.uniform(1.5,5.0),2)
        attr   = emp["Employment_Status"] in ["Resigned","Terminated"] and emp.get("Termination_Date","") and emp["Termination_Date"][:4]==str(yr)
        hr_rows.append({
            "HR_Record_ID": hid,"Date_ID": did,"Employee_ID": eid,"Department_ID": dept,
            "Base_Salary": salary,"Bonus": round(salary*random.uniform(0,0.25),2),
            "Performance_Score": perf,
            "Training_Hours": random.randint(0,80),
            "Overtime_Hours": random.randint(0,200),
            "Attendance_Pct": round(random.uniform(75,100),2),
            "Satisfaction_Score": round(random.uniform(1.5,5.0),1),
            "Attrition_Flag": bool(attr),
            "Attrition_Reason": random.choice(["Better Opportunity","Work-Life Balance","Compensation","Personal","Involuntary"]) if attr else None,
        })
        hid += 1
df_hr = pd.DataFrame(hr_rows)
df_hr.to_csv(f"{OUT}/fact_hr.csv", index=False)
print(f"  HR rows: {len(df_hr)}")

# Fact_SupplyChain (15,000 shipments)
sc_rows = []
sc_statuses = ["Delivered","Delivered","Delivered","In Transit","Delayed","Pending","Cancelled"]
modes = ["Air","Sea","Road","Rail","Multi-Modal"]
for i in range(1,15001):
    sup_id = random.randint(1,len(SUPPLIERS))
    wid    = random.randint(1,len(WAREHOUSES))
    pid    = random.randint(1,len(df_prod))
    ord_did = random.choice(date_ids_tx)
    delay  = max(0, int(np.random.exponential(2)))
    exp_did = min(ord_did + 14, max(date_ids_tx))
    act_did = min(exp_did + delay, max(date_ids_tx))
    qty    = random.randint(50,2000)
    uc     = float(df_prod[df_prod["Product_ID"]==pid]["Unit_Cost"].values[0])
    sc_rows.append({
        "Shipment_ID": i,"Date_ID": ord_did,"Supplier_ID": sup_id,
        "Warehouse_ID": wid,"Product_ID": pid,
        "Order_Date_ID": ord_did,"Expected_Date_ID": exp_did,"Actual_Date_ID": act_did,
        "Quantity_Ordered": qty,"Quantity_Received": qty - random.randint(0,5),
        "Unit_Cost": uc,"Total_Cost": round(qty*uc,2),
        "Delivery_Time_Days": 14+delay,"Delay_Days": delay,
        "Is_On_Time": delay==0,"Defect_Units": random.randint(0,10),
        "Defect_Rate_Pct": round(random.uniform(0,3),2),
        "Shipment_Status": ("Delayed" if delay>0 and act_did<=max(date_ids_tx) else random.choice(sc_statuses)),
        "Transport_Mode": random.choice(modes),
    })
df_sc = pd.DataFrame(sc_rows)
df_sc.to_csv(f"{OUT}/fact_supplychain.csv", index=False)
print(f"  Supply Chain rows: {len(df_sc)}")

print("\n✅ All synthetic data generated successfully!")
print(f"   Output folder: {OUT}")
