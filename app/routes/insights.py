"""
GET /api/insights — Top gainers, losers, and most volatile stocks.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Company, StockData
from app.schemas import InsightsResponse, InsightItem
from app.services.metrics import get_volatility_score
from app.services.cache import cached

router = APIRouter(prefix="/api", tags=["Insights"])


@router.get("/insights", response_model=InsightsResponse, summary="Market insights")
def get_insights(db: Session = Depends(get_db)):
    """
    Returns top 5 gainers, top 5 losers (by latest daily return),
    and the 5 most volatile stocks.
    """
    companies = db.query(Company).all()

    daily_returns = []
    volatilities = []

    for c in companies:
        latest = (
            db.query(StockData)
            .filter(StockData.symbol == c.symbol)
            .order_by(StockData.date.desc())
            .first()
        )
        if latest and latest.daily_return is not None:
            daily_returns.append({
                "symbol": c.symbol,
                "company_name": c.name,
                "value": round(latest.daily_return * 100, 2),  # percentage
            })

        vol = get_volatility_score(db, c.symbol)
        if vol is not None:
            volatilities.append({
                "symbol": c.symbol,
                "company_name": c.name,
                "value": round(vol * 100, 2),  # percentage
            })

    # Sort for gainers (highest return) and losers (lowest return)
    sorted_by_return = sorted(daily_returns, key=lambda x: x["value"], reverse=True)
    top_gainers = [InsightItem(**item) for item in sorted_by_return[:5]]
    top_losers = [InsightItem(**item) for item in sorted_by_return[-5:][::-1]]

    # Most volatile
    sorted_by_vol = sorted(volatilities, key=lambda x: x["value"], reverse=True)
    most_volatile = [InsightItem(**item) for item in sorted_by_vol[:5]]

    return InsightsResponse(
        top_gainers=top_gainers,
        top_losers=top_losers,
        most_volatile=most_volatile,
    )
