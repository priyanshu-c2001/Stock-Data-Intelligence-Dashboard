"""
GET /api/predict/{symbol} — ML-based price prediction.
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import date, timedelta
from app.database import get_db
from app.models import Company, StockData
from app.schemas import PredictionResponse, PredictionPoint, StockDataOut
from app.services.predictor import predict_prices

router = APIRouter(prefix="/api", tags=["Prediction"])


@router.get(
    "/predict/{symbol}",
    response_model=PredictionResponse,
    summary="Predict future stock prices",
)
def get_prediction(
    symbol: str,
    days: int = Query(30, ge=7, le=90, description="Number of days to predict"),
    db: Session = Depends(get_db),
):
    """
    Uses a Linear Regression model trained on historical data to predict
    future closing prices for the given stock.

    - **symbol**: Stock ticker (e.g., RELIANCE)
    - **days**: Number of trading days to forecast (default: 30)
    """
    symbol = symbol.upper()

    company = db.query(Company).filter(Company.symbol == symbol).first()
    if not company:
        raise HTTPException(status_code=404, detail=f"Company '{symbol}' not found")

    result = predict_prices(db, symbol, forecast_days=days)

    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])

    predictions = [
        PredictionPoint(date=p["date"], predicted_close=p["predicted_close"])
        for p in result["predictions"]
    ]

    # Also return recent historical data for context (last 90 days)
    cutoff = date.today() - timedelta(days=90)
    hist_rows = (
        db.query(StockData)
        .filter(StockData.symbol == symbol, StockData.date >= cutoff)
        .order_by(StockData.date.asc())
        .all()
    )
    historical = [
        StockDataOut(
            date=r.date, open=r.open, high=r.high, low=r.low,
            close=r.close, volume=r.volume,
            daily_return=r.daily_return, ma_7=r.ma_7,
        )
        for r in hist_rows
    ]

    return PredictionResponse(
        symbol=symbol,
        company_name=company.name,
        model_type=result["model_type"],
        r2_score=result["r2_score"],
        predictions=predictions,
        historical_close=historical,
    )
