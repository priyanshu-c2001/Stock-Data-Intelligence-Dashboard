"""
Metrics service — 52-week stats, volatility, correlation, and sentiment index.
"""
import numpy as np
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import date, timedelta
from app.models import StockData


def get_52_week_stats(db: Session, symbol: str) -> dict:
    """Calculate 52-week high, low, and average close for a symbol."""
    cutoff = date.today() - timedelta(weeks=52)

    result = db.query(
        func.max(StockData.high).label("high_52"),
        func.min(StockData.low).label("low_52"),
        func.avg(StockData.close).label("avg_close"),
    ).filter(
        StockData.symbol == symbol,
        StockData.date >= cutoff,
    ).first()

    return {
        "high_52_week": round(result.high_52, 2) if result.high_52 else None,
        "low_52_week": round(result.low_52, 2) if result.low_52 else None,
        "avg_close": round(result.avg_close, 2) if result.avg_close else None,
    }


def get_volatility_score(db: Session, symbol: str) -> float | None:
    """
    Annualized volatility = std(daily_return) * sqrt(252).
    Uses last 252 trading days.
    """
    rows = (
        db.query(StockData.daily_return)
        .filter(StockData.symbol == symbol, StockData.daily_return.isnot(None))
        .order_by(StockData.date.desc())
        .limit(252)
        .all()
    )
    if len(rows) < 20:
        return None

    returns = [r[0] for r in rows if r[0] is not None]
    std = np.std(returns, ddof=1)
    annualized = std * np.sqrt(252)
    return round(float(annualized), 4)


def get_total_return(db: Session, symbol: str, days: int = 365) -> float | None:
    """Total return over the given period as a percentage."""
    cutoff = date.today() - timedelta(days=days)
    first = (
        db.query(StockData.close)
        .filter(StockData.symbol == symbol, StockData.date >= cutoff)
        .order_by(StockData.date.asc())
        .first()
    )
    last = (
        db.query(StockData.close)
        .filter(StockData.symbol == symbol)
        .order_by(StockData.date.desc())
        .first()
    )
    if first and last and first[0] and first[0] != 0:
        return round(((last[0] - first[0]) / first[0]) * 100, 2)
    return None


def get_correlation(db: Session, symbol1: str, symbol2: str) -> float | None:
    """
    Pearson correlation of daily returns between two stocks.
    Uses the overlapping date range.
    """
    rows1 = {
        r.date: r.daily_return
        for r in db.query(StockData.date, StockData.daily_return)
        .filter(StockData.symbol == symbol1, StockData.daily_return.isnot(None))
        .all()
    }
    rows2 = {
        r.date: r.daily_return
        for r in db.query(StockData.date, StockData.daily_return)
        .filter(StockData.symbol == symbol2, StockData.daily_return.isnot(None))
        .all()
    }

    common_dates = sorted(set(rows1.keys()) & set(rows2.keys()))
    if len(common_dates) < 20:
        return None

    r1 = [rows1[d] for d in common_dates]
    r2 = [rows2[d] for d in common_dates]

    corr_matrix = np.corrcoef(r1, r2)
    return round(float(corr_matrix[0, 1]), 4)


def get_sentiment_index(db: Session, symbol: str) -> float | None:
    """
    Mock Sentiment Index — a composite score based on:
      1. Price momentum (last 30-day return)        → weight 0.4
      2. Volume trend (avg vol last 7d vs last 30d) → weight 0.3
      3. Volatility (inverse, lower = better)       → weight 0.3

    Scaled to 0–100 where 100 = very bullish.
    """
    # Price momentum
    momentum = get_total_return(db, symbol, days=30)
    if momentum is None:
        return None

    # Normalize momentum to 0–100 (clip at ±20%)
    mom_score = max(0, min(100, (momentum + 20) * 2.5))

    # Volume trend
    rows_7 = (
        db.query(StockData.volume)
        .filter(StockData.symbol == symbol, StockData.volume.isnot(None))
        .order_by(StockData.date.desc())
        .limit(7)
        .all()
    )
    rows_30 = (
        db.query(StockData.volume)
        .filter(StockData.symbol == symbol, StockData.volume.isnot(None))
        .order_by(StockData.date.desc())
        .limit(30)
        .all()
    )
    if rows_7 and rows_30:
        avg_7 = np.mean([r[0] for r in rows_7])
        avg_30 = np.mean([r[0] for r in rows_30])
        vol_ratio = avg_7 / avg_30 if avg_30 > 0 else 1.0
        vol_score = max(0, min(100, vol_ratio * 50))
    else:
        vol_score = 50.0

    # Volatility (lower = higher score)
    volatility = get_volatility_score(db, symbol)
    if volatility is not None:
        # Typical range 0.1 – 0.8; invert and scale to 0–100
        inv_vol = max(0, min(100, (1 - volatility) * 100))
    else:
        inv_vol = 50.0

    sentiment = 0.4 * mom_score + 0.3 * vol_score + 0.3 * inv_vol
    return round(float(sentiment), 1)
