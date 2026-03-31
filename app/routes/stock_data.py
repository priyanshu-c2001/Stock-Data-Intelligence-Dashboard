"""
GET /api/data/{symbol} — Returns historical stock data for a company.
"""
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from datetime import date, timedelta
from app.database import get_db
from app.models import StockData, Company
from app.schemas import StockDataResponse, StockDataOut
from app.services.cache import cached

router = APIRouter(prefix="/api", tags=["Stock Data"])


@router.get("/data/{symbol}", response_model=StockDataResponse, summary="Get stock data")
def get_stock_data(
    symbol: str,
    days: int = Query(30, ge=1, le=730, description="Number of days of data to return"),
    db: Session = Depends(get_db),
):
    """
    Returns the last N days of stock data for a given symbol.

    - **symbol**: Stock ticker (e.g., RELIANCE, TCS, INFY)
    - **days**: Number of trading days to return (default: 30, max: 730)
    """
    symbol = symbol.upper()

    # Verify company exists
    company = db.query(Company).filter(Company.symbol == symbol).first()
    if not company:
        raise HTTPException(status_code=404, detail=f"Company '{symbol}' not found")

    cutoff = date.today() - timedelta(days=days)

    rows = (
        db.query(StockData)
        .filter(StockData.symbol == symbol, StockData.date >= cutoff)
        .order_by(StockData.date.asc())
        .all()
    )

    data = [
        StockDataOut(
            date=r.date,
            open=r.open,
            high=r.high,
            low=r.low,
            close=r.close,
            volume=r.volume,
            daily_return=r.daily_return,
            ma_7=r.ma_7,
        )
        for r in rows
    ]

    return StockDataResponse(
        symbol=symbol,
        company_name=company.name,
        data=data,
        total_records=len(data),
    )
