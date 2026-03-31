"""
GET /api/compare — Compare two stocks side by side.
"""
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from datetime import date, timedelta
from app.database import get_db
from app.models import Company, StockData
from app.schemas import CompareResponse, CompareItem, StockDataOut
from app.services.metrics import (
    get_52_week_stats,
    get_volatility_score,
    get_total_return,
    get_correlation,
)

router = APIRouter(prefix="/api", tags=["Compare"])


def _build_compare_item(db: Session, symbol: str, days: int) -> CompareItem:
    """Build a CompareItem for one stock."""
    company = db.query(Company).filter(Company.symbol == symbol).first()
    if not company:
        raise HTTPException(status_code=404, detail=f"Company '{symbol}' not found")

    stats = get_52_week_stats(db, symbol)
    volatility = get_volatility_score(db, symbol)
    total_ret = get_total_return(db, symbol, days=days)

    cutoff = date.today() - timedelta(days=days)
    rows = (
        db.query(StockData)
        .filter(StockData.symbol == symbol, StockData.date >= cutoff)
        .order_by(StockData.date.asc())
        .all()
    )

    data = [
        StockDataOut(
            date=r.date, open=r.open, high=r.high, low=r.low,
            close=r.close, volume=r.volume,
            daily_return=r.daily_return, ma_7=r.ma_7,
        )
        for r in rows
    ]

    return CompareItem(
        symbol=symbol,
        company_name=company.name,
        high_52_week=stats["high_52_week"],
        low_52_week=stats["low_52_week"],
        avg_close=stats["avg_close"],
        volatility_score=volatility,
        total_return_pct=total_ret,
        data=data,
    )


@router.get("/compare", response_model=CompareResponse, summary="Compare two stocks")
def compare_stocks(
    symbol1: str = Query(..., description="First stock symbol (e.g., INFY)"),
    symbol2: str = Query(..., description="Second stock symbol (e.g., TCS)"),
    days: int = Query(90, ge=1, le=730, description="Comparison period in days"),
    db: Session = Depends(get_db),
):
    """
    Compare two stocks' performance over a given period.
    Returns summary stats, historical data, and the Pearson correlation
    between daily returns of the two stocks.
    """
    s1 = symbol1.upper()
    s2 = symbol2.upper()

    item1 = _build_compare_item(db, s1, days)
    item2 = _build_compare_item(db, s2, days)
    corr = get_correlation(db, s1, s2)

    return CompareResponse(symbol1=item1, symbol2=item2, correlation=corr)
