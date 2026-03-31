"""
SQLAlchemy ORM models for the stock data platform.
"""
from sqlalchemy import Column, Integer, String, Float, Date, UniqueConstraint
from app.database import Base


class Company(Base):
    """Represents a listed company."""
    __tablename__ = "companies"

    id = Column(Integer, primary_key=True, autoincrement=True)
    symbol = Column(String(20), unique=True, nullable=False, index=True)
    name = Column(String(100), nullable=False)
    sector = Column(String(50), nullable=False)

    def __repr__(self):
        return f"<Company(symbol={self.symbol}, name={self.name})>"


class StockData(Base):
    """Daily OHLCV stock data with calculated metrics."""
    __tablename__ = "stock_data"

    id = Column(Integer, primary_key=True, autoincrement=True)
    symbol = Column(String(20), nullable=False, index=True)
    date = Column(Date, nullable=False, index=True)
    open = Column(Float)
    high = Column(Float)
    low = Column(Float)
    close = Column(Float)
    volume = Column(Float)
    daily_return = Column(Float)   # (close - open) / open
    ma_7 = Column(Float)          # 7-day moving average of close

    __table_args__ = (
        UniqueConstraint("symbol", "date", name="uq_symbol_date"),
    )

    def __repr__(self):
        return f"<StockData(symbol={self.symbol}, date={self.date}, close={self.close})>"
