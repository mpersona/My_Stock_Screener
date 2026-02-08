"""
Stock data model for caching market data.

This model stores stock information fetched from Yahoo Finance.
Data is cached locally to avoid hitting API rate limits.
"""
from sqlalchemy import Column, String, Float, DateTime, Integer
from sqlalchemy.sql import func
from datetime import datetime

from app.core.database import Base


class Stock(Base):
    """Cached stock data from Yahoo Finance.

    Attributes:
        ticker: Stock symbol (e.g., 'AAPL', 'LMT')
        name: Company name
        sector: Industry sector (Defense, Automation, etc.)
        sub_sector: More specific classification
        market_cap: Market capitalization in USD
        price: Current stock price
        ma_50: 50-day moving average
        ma_200: 200-day moving average
        avg_volume: Average trading volume
        current_volume: Most recent trading volume
        price_vs_ma50: Percentage above/below 50-day MA
        volume_vs_avg: Percentage above/below average volume
        last_updated: When this data was last fetched
    """
    __tablename__ = "stocks"

    ticker = Column(String(10), primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    sector = Column(String(50), nullable=False, index=True)
    sub_sector = Column(String(50), nullable=True)

    # Price data
    market_cap = Column(Float, nullable=True)
    price = Column(Float, nullable=True)
    ma_50 = Column(Float, nullable=True)
    ma_200 = Column(Float, nullable=True)

    # Volume data
    avg_volume = Column(Float, nullable=True)
    current_volume = Column(Float, nullable=True)

    # Calculated metrics (stored for quick filtering)
    price_vs_ma50 = Column(Float, nullable=True)  # Percentage
    volume_vs_avg = Column(Float, nullable=True)  # Percentage

    # Metadata
    last_updated = Column(DateTime, default=func.now(), onupdate=func.now())

    def __repr__(self) -> str:
        return f"<Stock {self.ticker}: {self.name}>"

    def to_dict(self) -> dict:
        """Convert model to dictionary for API responses."""
        return {
            "ticker": self.ticker,
            "name": self.name,
            "sector": self.sector,
            "sub_sector": self.sub_sector,
            "market_cap": self.market_cap,
            "price": self.price,
            "ma_50": self.ma_50,
            "ma_200": self.ma_200,
            "avg_volume": self.avg_volume,
            "current_volume": self.current_volume,
            "price_vs_ma50": self.price_vs_ma50,
            "volume_vs_avg": self.volume_vs_avg,
            "last_updated": self.last_updated.isoformat() if self.last_updated else None,
        }
