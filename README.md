# 📈 StockPulse — Stock Data Intelligence Dashboard

A full-stack financial data platform that collects, cleans, analyzes, and visualizes Indian stock market data with AI-powered price predictions.

![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi)
![SQLite](https://img.shields.io/badge/SQLite-3-003B57?logo=sqlite)
![Chart.js](https://img.shields.io/badge/Chart.js-4.4-FF6384?logo=chart.js)
![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?logo=docker)

---

## 🚀 Features

### Part 1 — Data Collection & Preparation
- Fetches **1 year** of daily OHLCV data for **15 major NSE-listed Indian stocks** via `yfinance`
- Automated data cleaning with Pandas: missing value imputation (forward-fill + backward-fill), date normalization, timezone handling
- **Calculated Metrics**:
  - **Daily Return** = `(Close - Open) / Open`
  - **7-Day Simple Moving Average** on close prices
  - **52-Week High/Low** per symbol
- **Custom Metrics**:
  - **Volatility Score** — Annualized standard deviation of daily returns
  - **Correlation Analysis** — Pearson correlation between any two stocks
  - **Sentiment Index** — Composite score (0–100) based on price momentum, volume trend, and inverse volatility

### Part 2 — Backend API Development
- **6 REST API endpoints** built with FastAPI
- Full **Swagger/OpenAPI** documentation at `/docs`
- In-memory TTL caching for performance
- Clean architecture: routes → services → ORM → SQLite

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/companies` | GET | Returns all available companies |
| `/api/data/{symbol}?days=N` | GET | Returns N days of stock data (default: 30) |
| `/api/summary/{symbol}` | GET | 52-week high, low, avg close, volatility, sentiment |
| `/api/compare?symbol1=X&symbol2=Y` | GET | Compare two stocks with correlation |
| `/api/insights` | GET | Top gainers, losers, most volatile |
| `/api/predict/{symbol}?days=N` | GET | AI price prediction (Linear Regression) |

### Part 3 — Visualization Dashboard
- **Premium dark-themed** single-page dashboard
- Interactive Chart.js charts with **3 view modes**: Price + MA, Volume, Daily Returns
- Real-time company search and **sector filtering**
- **Market Insights**: Top Gainers, Top Losers, Most Volatile (clickable)
- **Stock Comparison** mode with normalized performance charts and Pearson correlation
- Summary cards: 52W High/Low, Avg Close, Volatility, Sentiment gauge
- Glassmorphism design, micro-animations, responsive layout

### Part 4 — Optional Add-ons ✅
- **🧠 AI/ML Feature**: Linear Regression price prediction with feature engineering (lagged prices, momentum, MA) — visualized on the chart with a purple dashed line
- **⚡ Caching**: In-memory TTL cache (5 minutes) using `cachetools` for API responses
- **🧩 Docker**: Full `Dockerfile` and `docker-compose.yml` for one-command deployment
- **📊 R² Score**: Model accuracy metric displayed alongside predictions

---

## 🏗️ Project Structure

```
├── app/
│   ├── main.py              # FastAPI entry point
│   ├── config.py             # Settings & stock universe
│   ├── database.py           # SQLAlchemy setup
│   ├── models.py             # ORM models
│   ├── schemas.py            # Pydantic response schemas
│   ├── routes/
│   │   ├── companies.py      # /api/companies
│   │   ├── stock_data.py     # /api/data/{symbol}
│   │   ├── summary.py        # /api/summary/{symbol}
│   │   ├── compare.py        # /api/compare
│   │   ├── insights.py       # /api/insights
│   │   └── predict.py        # /api/predict/{symbol}
│   └── services/
│       ├── data_fetcher.py   # yfinance data fetching + cleaning
│       ├── metrics.py        # 52-week stats, volatility, correlation, sentiment
│       ├── cache.py          # TTL in-memory cache
│       └── predictor.py      # ML price prediction (Linear Regression)
├── frontend/
│   ├── index.html            # Dashboard UI
│   ├── css/style.css         # Premium dark theme
│   └── js/
│       ├── api.js            # API client
│       ├── charts.js         # Chart.js configurations
│       └── app.js            # Main controller
├── scripts/
│   └── seed_data.py          # Database seeding script
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

---

## ⚙️ Setup & Installation

### Prerequisites
- Python 3.11+ installed
- Internet connection (for fetching stock data)

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/stock-data-intelligence-dashboard.git
cd stock-data-intelligence-dashboard
```

### 2. Create a Virtual Environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Seed the Database
This fetches stock data from Yahoo Finance and populates the SQLite database:
```bash
python scripts/seed_data.py
```
> ⏱️ This takes about 1–2 minutes depending on your internet speed.

### 5. Start the Server
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 6. Open the Dashboard
- **Dashboard**: [http://localhost:8000](http://localhost:8000)
- **API Docs (Swagger)**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc**: [http://localhost:8000/redoc](http://localhost:8000/redoc)

---

## 🐳 Docker Deployment

```bash
# Build and run
docker-compose up --build

# Access at http://localhost:8000
```

---

## 📊 Stock Universe

The dashboard tracks **15 major NSE-listed companies** across multiple sectors:

| Symbol | Company | Sector |
|--------|---------|--------|
| RELIANCE | Reliance Industries | Energy |
| TCS | Tata Consultancy Services | IT |
| INFY | Infosys | IT |
| HDFCBANK | HDFC Bank | Banking |
| ICICIBANK | ICICI Bank | Banking |
| SBIN | State Bank of India | Banking |
| BHARTIARTL | Bharti Airtel | Telecom |
| ITC | ITC Ltd | FMCG |
| KOTAKBANK | Kotak Mahindra Bank | Banking |
| LT | Larsen & Toubro | Infrastructure |
| AXISBANK | Axis Bank | Banking |
| MARUTI | Maruti Suzuki | Automobile |
| WIPRO | Wipro | IT |
| BAJFINANCE | Bajaj Finance | Finance |
| TATAMOTORS | Tata Motors | Automobile |

---

## 🧠 AI Price Prediction — How It Works

The prediction model uses **Linear Regression** with the following engineered features:

1. **Day Index** — Captures the overall trend direction
2. **Lag-1 Close** — Previous day's closing price
3. **Lag-3 Close** — 3-day lookback
4. **Lag-7 Close** — Weekly lookback
5. **7-Day Moving Average** — Smoothed price trend
6. **7-Day Momentum** — Price change over the last week

The model generates a **30-day forecast** by recursively feeding predictions back as inputs. The **R² score** is displayed to indicate model accuracy on historical data.

> **Note**: This is a demonstration model. Real-world financial prediction requires significantly more sophisticated approaches (LSTM, ARIMA, sentiment analysis, etc.).

---

## 📐 Custom Metrics Explained

### Volatility Score
```
Annualized Volatility = std(daily_returns) × √252
```
Measures how much a stock's price fluctuates. Higher = more risky.

### Sentiment Index (0–100)
A composite score combining:
- **Price Momentum (40%)** — 30-day total return, normalized to 0–100
- **Volume Trend (30%)** — Ratio of 7-day avg volume to 30-day avg volume
- **Inverse Volatility (30%)** — Lower volatility = higher sentiment score

A score above 60 = **Bullish** 🟢, 40–60 = **Neutral** 🟡, below 40 = **Bearish** 🔴

---

## 🛠️ Technologies Used

| Technology | Purpose |
|-----------|---------|
| **Python 3.11** | Core language |
| **FastAPI** | REST API framework with automatic OpenAPI docs |
| **SQLAlchemy** | ORM for SQLite database |
| **SQLite** | Lightweight embedded database |
| **yfinance** | Yahoo Finance data fetching |
| **Pandas & NumPy** | Data cleaning, transformation, and analysis |
| **scikit-learn** | Linear Regression for price prediction |
| **cachetools** | In-memory TTL caching |
| **Chart.js** | Interactive chart visualization |
| **HTML/CSS/JS** | Premium dark-themed frontend |
| **Docker** | Containerized deployment |

---

## 📝 License

This project was created as part of an internship assignment. Feel free to use and modify.

---

*Built with ❤️ using Python, FastAPI, and Chart.js*
