"""
FastAPI main application — entry point.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os

from app.config import CORS_ORIGINS
from app.database import init_db

# Import route modules
from app.routes import companies, stock_data, summary, compare, insights, predict

# ─── App Initialization ─────────────────────────────────────
app = FastAPI(
    title="Stock Data Intelligence Dashboard",
    description=(
        "A mini financial data platform providing REST APIs for Indian stock market data. "
        "Includes data collection from NSE via yfinance, calculated metrics (daily return, "
        "7-day MA, volatility, sentiment), stock comparison with correlation analysis, "
        "and ML-based price predictions."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ─── CORS Middleware ─────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Include Routers ────────────────────────────────────────
app.include_router(companies.router)
app.include_router(stock_data.router)
app.include_router(summary.router)
app.include_router(compare.router)
app.include_router(insights.router)
app.include_router(predict.router)

# ─── Static Files (Frontend) ────────────────────────────────
FRONTEND_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
if os.path.isdir(FRONTEND_DIR):
    app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")


@app.get("/", include_in_schema=False)
async def serve_frontend():
    """Serve the dashboard frontend."""
    index_path = os.path.join(FRONTEND_DIR, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "Stock Data Intelligence Dashboard API", "docs": "/docs"}


# ─── Startup Event ──────────────────────────────────────────
@app.on_event("startup")
def on_startup():
    """Initialize the database on startup."""
    init_db()
    print("✓ Database initialized")
    print("✓ Stock Data Intelligence Dashboard is running!")
    print("  → API docs: http://localhost:8000/docs")
    print("  → Dashboard: http://localhost:8000/")
