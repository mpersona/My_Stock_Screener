"""
Watchlist model for tracking stocks of interest.

Users can add stocks to their watchlist with notes, triggers, and stop levels.
"""
from sqlalchemy import Column, String, Float, DateTime, Integer, Text
from sqlalchemy.sql import func
from datetime import datetime

from app.core.database import Base


class WatchlistItem(Base):
    """A stock on the user's watchlist.

    Attributes:
        id: Unique identifier
        ticker: Stock symbol
        sector: Industry sector
        entry_trigger: Notes on what would trigger a buy
        stop_level: Price level for stop-loss
        target_price: Optional price target
        notes: Free-form notes about this stock
        rating: User rating (1-5 stars)
        added_date: When added to watchlist
        last_reviewed: When last reviewed by user
    """
    __tablename__ = "watchlist"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ticker = Column(String(10), nullable=False, index=True)
    sector = Column(String(50), nullable=True)

    # Trading notes
    entry_trigger = Column(Text, nullable=True)  # What triggers a buy?
    stop_level = Column(Float, nullable=True)    # Stop-loss price
    target_price = Column(Float, nullable=True)  # Price target

    # User notes
    notes = Column(Text, nullable=True)
    rating = Column(Integer, nullable=True)  # 1-5 stars

    # Timestamps
    added_date = Column(DateTime, default=func.now())
    last_reviewed = Column(DateTime, default=func.now(), onupdate=func.now())

    def __repr__(self) -> str:
        return f"<WatchlistItem {self.id}: {self.ticker}>"

    def to_dict(self) -> dict:
        """Convert model to dictionary for API responses."""
        return {
            "id": self.id,
            "ticker": self.ticker,
            "sector": self.sector,
            "entry_trigger": self.entry_trigger,
            "stop_level": self.stop_level,
            "target_price": self.target_price,
            "notes": self.notes,
            "rating": self.rating,
            "added_date": self.added_date.isoformat() if self.added_date else None,
            "last_reviewed": self.last_reviewed.isoformat() if self.last_reviewed else None,
        }
