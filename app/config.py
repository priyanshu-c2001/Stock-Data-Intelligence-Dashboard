"""
Application configuration and constants.
"""
import os

# ─── Database ───────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)

DATABASE_URL = f"sqlite:///{os.path.join(DATA_DIR, 'stock_data.db')}"

# ─── Stock Universe ─────────────────────────────────────────
# 15 major NSE-listed Indian companies
STOCK_UNIVERSE = {
    "RELIANCE":   {"name": "Reliance Industries Ltd",       "sector": "Energy"},
    "TCS":        {"name": "Tata Consultancy Services Ltd", "sector": "IT"},
    "INFY":       {"name": "Infosys Ltd",                   "sector": "IT"},
    "HDFCBANK":   {"name": "HDFC Bank Ltd",                 "sector": "Banking"},
    "ICICIBANK":  {"name": "ICICI Bank Ltd",                "sector": "Banking"},
    "SBIN":       {"name": "State Bank of India",           "sector": "Banking"},
    "BHARTIARTL": {"name": "Bharti Airtel Ltd",             "sector": "Telecom"},
    "ITC":        {"name": "ITC Ltd",                       "sector": "FMCG"},
    "KOTAKBANK":  {"name": "Kotak Mahindra Bank Ltd",       "sector": "Banking"},
    "LT":         {"name": "Larsen & Toubro Ltd",           "sector": "Infrastructure"},
    "AXISBANK":   {"name": "Axis Bank Ltd",                 "sector": "Banking"},
    "MARUTI":     {"name": "Maruti Suzuki India Ltd",       "sector": "Automobile"},
    "WIPRO":      {"name": "Wipro Ltd",                     "sector": "IT"},
    "BAJFINANCE": {"name": "Bajaj Finance Ltd",             "sector": "Finance"},
    "TATAMOTORS": {"name": "Tata Motors Ltd",               "sector": "Automobile"},
}

# Yahoo Finance requires .NS suffix for NSE stocks
def get_yf_symbol(symbol: str) -> str:
    """Convert local symbol to Yahoo Finance NSE ticker."""
    return f"{symbol}.NS"

# ─── API Settings ───────────────────────────────────────────
API_PREFIX = "/api"
CORS_ORIGINS = ["*"]

# ─── Cache Settings ─────────────────────────────────────────
CACHE_TTL_SECONDS = 300  # 5 minutes
CACHE_MAX_SIZE = 128
