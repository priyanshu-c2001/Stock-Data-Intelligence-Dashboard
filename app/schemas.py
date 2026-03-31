"""
Pydantic response schemas for API endpoints.
"""
from pydantic import BaseModel
from typing import List, Optional
from datetime import date


# ─── Company ────────────────────────────────────────────────

class CompanyOut(BaseModel):
    symbol: str
    name: str
    sector: str

    class Config:
        from_attributes = True


# ─── Stock Data ─────────────────────────────────────────────

class StockDataOut(BaseModel):
    date: date
    open: Optional[float] = None
    high: Optional[float] = None
    low: Optional[float] = None
    close: Optional[float] = None
    volume: Optional[float] = None
    daily_return: Optional[float] = None
    ma_7: Optional[float] = None

    class Config:
        from_attributes = True


class StockDataResponse(BaseModel):
    symbol: str
    company_name: str
    data: List[StockDataOut]
    total_records: int


# ─── Summary ────────────────────────────────────────────────

class SummaryOut(BaseModel):
    symbol: str
    company_name: str
    high_52_week: Optional[float] = None
    low_52_week: Optional[float] = None
    avg_close: Optional[float] = None
    volatility_score: Optional[float] = None
    latest_close: Optional[float] = None
    latest_daily_return: Optional[float] = None
    sentiment_index: Optional[float] = None


# ─── Compare ────────────────────────────────────────────────

class CompareItem(BaseModel):
    symbol: str
    company_name: str
    high_52_week: Optional[float] = None
    low_52_week: Optional[float] = None
    avg_close: Optional[float] = None
    volatility_score: Optional[float] = None
    total_return_pct: Optional[float] = None
    data: List[StockDataOut]


class CompareResponse(BaseModel):
    symbol1: CompareItem
    symbol2: CompareItem
    correlation: Optional[float] = None


# ─── Insights ───────────────────────────────────────────────

class InsightItem(BaseModel):
    symbol: str
    company_name: str
    value: float


class InsightsResponse(BaseModel):
    top_gainers: List[InsightItem]
    top_losers: List[InsightItem]
    most_volatile: List[InsightItem]


# ─── Prediction ─────────────────────────────────────────────

class PredictionPoint(BaseModel):
    date: date
    predicted_close: float


class PredictionResponse(BaseModel):
    symbol: str
    company_name: str
    model_type: str
    r2_score: float
    predictions: List[PredictionPoint]
    historical_close: List[StockDataOut]
