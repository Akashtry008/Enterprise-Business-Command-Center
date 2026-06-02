"""
EBCC - FastAPI Backend: Main Entry Point
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import executive, sales, customers, supply_chain, inventory, financial, hr, risk, predictive, ai_insights

app = FastAPI(
    title="Enterprise Business Command Center API",
    description="EBCC — Enterprise-grade analytics platform API serving 10 analytical modules.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(executive.router,    prefix="/api/executive",    tags=["Executive Dashboard"])
app.include_router(sales.router,        prefix="/api/sales",        tags=["Sales Analytics"])
app.include_router(customers.router,    prefix="/api/customers",    tags=["Customer Analytics"])
app.include_router(supply_chain.router, prefix="/api/supply-chain", tags=["Supply Chain"])
app.include_router(inventory.router,    prefix="/api/inventory",    tags=["Inventory"])
app.include_router(financial.router,    prefix="/api/financial",    tags=["Financial Analytics"])
app.include_router(hr.router,           prefix="/api/hr",           tags=["HR Analytics"])
app.include_router(risk.router,         prefix="/api/risk",         tags=["Risk Intelligence"])
app.include_router(predictive.router,   prefix="/api/predictive",   tags=["Predictive Analytics"])
app.include_router(ai_insights.router,  prefix="/api/ai-insights",  tags=["AI Business Insights"])

@app.get("/", tags=["Health"])
def root():
    return {"status": "online", "platform": "Enterprise Business Command Center", "version": "1.0.0", "modules": 10}

@app.get("/health", tags=["Health"])
def health():
    return {"status": "healthy"}
