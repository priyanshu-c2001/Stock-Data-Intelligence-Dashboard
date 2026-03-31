"""
Data fetcher service — uses yfinance to download and clean NSE stock data.
"""
import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from app.config import STOCK_UNIVERSE, get_yf_symbol


def fetch_stock_data(symbol: str, period: str = "1y") -> pd.DataFrame:
    """
    Fetch historical OHLCV data for a single stock from Yahoo Finance.

    Args:
        symbol: Local stock symbol (e.g. 'RELIANCE')
        period: Data period ('1y', '2y', '6mo', etc.)

    Returns:
        Cleaned pandas DataFrame with columns:
        [date, open, high, low, close, volume, daily_return, ma_7]
    """
    yf_symbol = get_yf_symbol(symbol)
    print(f"  Fetching {yf_symbol}...")

    ticker = yf.Ticker(yf_symbol)
    df = ticker.history(period=period, auto_adjust=True)

    if df.empty:
        print(f"  ⚠ No data returned for {yf_symbol}")
        return pd.DataFrame()

    # ── Clean & normalize ────────────────────────────────
    df = df.reset_index()

    # Handle multi-level columns from newer yfinance versions
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = [col[0] if col[1] == '' else col[0] for col in df.columns]

    # Rename columns to lowercase
    df.columns = [c.lower().replace(' ', '_') for c in df.columns]

    # Ensure 'date' column exists and is proper datetime
    if 'date' not in df.columns:
        # Sometimes the index reset gives 'Date' with capital D
        for col in df.columns:
            if 'date' in col.lower():
                df = df.rename(columns={col: 'date'})
                break

    # Convert date column — strip timezone if present
    df['date'] = pd.to_datetime(df['date']).dt.tz_localize(None).dt.date

    # Keep only needed columns
    keep_cols = ['date', 'open', 'high', 'low', 'close', 'volume']
    available = [c for c in keep_cols if c in df.columns]
    df = df[available].copy()

    # ── Handle missing values ────────────────────────────
    # Forward fill first, then backward fill any remaining NaNs at the start
    df[['open', 'high', 'low', 'close']] = (
        df[['open', 'high', 'low', 'close']]
        .ffill()
        .bfill()
    )
    df['volume'] = df['volume'].fillna(0)

    # Drop rows where close is still NaN (edge case)
    df = df.dropna(subset=['close'])

    # ── Calculated metrics ───────────────────────────────
    # Daily Return = (Close - Open) / Open
    df['daily_return'] = np.where(
        df['open'] != 0,
        (df['close'] - df['open']) / df['open'],
        0.0
    )
    df['daily_return'] = df['daily_return'].round(6)

    # 7-day Simple Moving Average of close
    df['ma_7'] = df['close'].rolling(window=7, min_periods=1).mean().round(2)

    # Round price columns
    for col in ['open', 'high', 'low', 'close']:
        df[col] = df[col].round(2)

    # Add symbol column
    df['symbol'] = symbol

    # Sort by date
    df = df.sort_values('date').reset_index(drop=True)

    print(f"  ✓ {symbol}: {len(df)} rows fetched")
    return df


def fetch_all_stocks(period: str = "1y") -> pd.DataFrame:
    """
    Fetch data for all stocks in the universe.
    Returns a combined DataFrame with a 'symbol' column.
    """
    all_frames = []
    for symbol in STOCK_UNIVERSE:
        try:
            df = fetch_stock_data(symbol, period)
            if not df.empty:
                all_frames.append(df)
        except Exception as e:
            print(f"  ✗ Error fetching {symbol}: {e}")
            continue

    if not all_frames:
        return pd.DataFrame()

    combined = pd.concat(all_frames, ignore_index=True)
    print(f"\n✓ Total: {len(combined)} rows across {len(all_frames)} stocks")
    return combined
