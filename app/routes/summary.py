"""
GET /api/summary/{symbol} — Returns 52-week summary stats for a company.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Company, StockData
from app.schemas import SummaryOut
from app.services.metrics import (
    get_52_week_stats,
    get_volatility_score,
    get_sentiment_index,
)
from app.services.cache import cached

router = APIRouter(prefix="/api", tags=["Summary"])


@router.get("/summary/{symbol}", response_model=SummaryOut, summary="52-week summary")
def get_summary(symbol: str, db: Session = Depends(get_db)):
    """
    Returns 52-week high, low, average close, volatility score,
    latest close, daily return, and a mock sentiment index for the given stock.
    """
    symbol = symbol.upper()

    company = db.query(Company).filter(Company.symbol == symbol).first()
    if not company:
        raise HTTPException(status_code=404, detail=f"Company '{symbol}' not found")

    stats = get_52_week_stats(db, symbol)
    volatility = get_volatility_score(db, symbol)
    sentiment = get_sentiment_index(db, symbol)

    # Latest data point
    latest = (
        db.query(StockData)
        .filter(StockData.symbol == symbol)
        .order_by(StockData.date.desc())
        .first()
    )

    return SummaryOut(
        symbol=symbol,
        company_name=company.name,
        high_52_week=stats["high_52_week"],
        low_52_week=stats["low_52_week"],
        avg_close=stats["avg_close"],
        volatility_score=volatility,
        latest_close=round(latest.close, 2) if latest and latest.close else None,
        latest_daily_return=latest.daily_return if latest else None,
        sentiment_index=sentiment,
    )
