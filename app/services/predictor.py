"""
ML Prediction service — Simple Linear Regression for stock price forecasting.
"""
import numpy as np
from datetime import date, timedelta
from sqlalchemy.orm import Session
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score
from app.models import StockData


def predict_prices(db: Session, symbol: str, forecast_days: int = 30) -> dict:
    """
    Train a linear regression model on historical close prices and
    predict the next `forecast_days` trading days.

    Features used:
      - Day index (ordinal trend)
      - Lagged close prices (1-day, 3-day, 7-day)
      - 7-day moving average

    Returns:
        dict with keys: model_type, r2_score, predictions [(date, price), ...]
    """
    # Fetch historical data
    rows = (
        db.query(StockData.date, StockData.close, StockData.ma_7)
        .filter(StockData.symbol == symbol, StockData.close.isnot(None))
        .order_by(StockData.date.asc())
        .all()
    )

    if len(rows) < 30:
        return {"error": "Not enough data for prediction (need ≥ 30 days)"}

    dates = [r[0] for r in rows]
    closes = [r[1] for r in rows]
    ma_7s = [r[2] if r[2] else r[1] for r in rows]

    # ── Feature Engineering ──────────────────────────────
    X, y = [], []
    for i in range(7, len(closes)):
        features = [
            float(i),                          # Day index (trend)
            closes[i - 1],                     # Lag-1
            closes[i - 3],                     # Lag-3
            closes[i - 7],                     # Lag-7
            ma_7s[i],                          # 7-day MA
            closes[i - 1] - closes[i - 7],    # Momentum (7-day diff)
        ]
        X.append(features)
        y.append(closes[i])

    X = np.array(X)
    y = np.array(y)

    # ── Train Model ──────────────────────────────────────
    model = LinearRegression()
    model.fit(X, y)

    # R² on training data
    y_pred_train = model.predict(X)
    r2 = r2_score(y, y_pred_train)

    # ── Generate Predictions ─────────────────────────────
    predictions = []
    last_closes = list(closes)
    last_ma_7s = list(ma_7s)
    last_date = dates[-1]

    for day_offset in range(1, forecast_days + 1):
        idx = len(closes) + day_offset - 1
        lag_1 = last_closes[-1]
        lag_3 = last_closes[-3] if len(last_closes) >= 3 else lag_1
        lag_7 = last_closes[-7] if len(last_closes) >= 7 else lag_1
        current_ma_7 = np.mean(last_closes[-7:])
        momentum = lag_1 - lag_7

        feat = np.array([[float(idx), lag_1, lag_3, lag_7, current_ma_7, momentum]])
        pred_price = float(model.predict(feat)[0])

        # Don't allow negative prices
        pred_price = max(pred_price, 0.01)

        # Calculate next business day
        pred_date = last_date + timedelta(days=day_offset)
        # Skip weekends
        while pred_date.weekday() >= 5:
            pred_date += timedelta(days=1)
            day_offset += 1

        predictions.append({
            "date": pred_date,
            "predicted_close": round(pred_price, 2),
        })

        # Update rolling window for next prediction
        last_closes.append(pred_price)
        last_ma_7s.append(current_ma_7)

    return {
        "model_type": "Linear Regression",
        "r2_score": round(float(r2), 4),
        "predictions": predictions,
    }
