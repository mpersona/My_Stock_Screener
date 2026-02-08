"""
Yahoo Finance data fetching service.

Uses yfinance library to fetch stock data including price, volume, and moving averages.
Data is cached in SQLite to avoid rate limiting and improve performance.
"""
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import json
from pathlib import Path
import asyncio
from concurrent.futures import ThreadPoolExecutor

from app.models.stock import Stock
from app.core.config import settings


# Thread pool for running yfinance calls (which are blocking)
_executor = ThreadPoolExecutor(max_workers=5)


def _load_stock_universe() -> list[dict]:
    """Load stock universe from JSON file."""
    universe_path = Path(__file__).parent.parent / "data" / "stock_universe.json"
    with open(universe_path, "r") as f:
        data = json.load(f)
    return data["stocks"]


def _fetch_stock_data_sync(ticker: str) -> Optional[dict]:
    """
    Fetch stock data from Yahoo Finance (synchronous).

    This function runs in a thread pool since yfinance is blocking.
    """
    try:
        stock = yf.Ticker(ticker)
        info = stock.info

        # Get historical data for moving averages
        hist = stock.history(period="1y")
        if hist.empty:
            return None

        # Calculate moving averages
        ma_50 = hist["Close"].rolling(window=50).mean().iloc[-1] if len(hist) >= 50 else None
        ma_200 = hist["Close"].rolling(window=200).mean().iloc[-1] if len(hist) >= 200 else None

        # Calculate average volume (20-day)
        avg_volume = hist["Volume"].rolling(window=20).mean().iloc[-1] if len(hist) >= 20 else None

        # Current values
        current_price = hist["Close"].iloc[-1] if not hist.empty else None
        current_volume = hist["Volume"].iloc[-1] if not hist.empty else None

        # Calculate percentages
        price_vs_ma50 = None
        if current_price and ma_50:
            price_vs_ma50 = ((current_price - ma_50) / ma_50) * 100

        volume_vs_avg = None
        if current_volume and avg_volume and avg_volume > 0:
            volume_vs_avg = ((current_volume - avg_volume) / avg_volume) * 100

        return {
            "ticker": ticker,
            "name": info.get("longName") or info.get("shortName", ticker),
            "market_cap": info.get("marketCap"),
            "price": current_price,
            "ma_50": ma_50,
            "ma_200": ma_200,
            "avg_volume": avg_volume,
            "current_volume": current_volume,
            "price_vs_ma50": price_vs_ma50,
            "volume_vs_avg": volume_vs_avg,
        }
    except Exception as e:
        print(f"Error fetching data for {ticker}: {e}")
        return None


async def fetch_stock_data(ticker: str) -> Optional[dict]:
    """
    Fetch stock data from Yahoo Finance (async wrapper).
    """
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(_executor, _fetch_stock_data_sync, ticker)


async def update_stock_cache(db: AsyncSession, ticker: str, sector: str, sub_sector: Optional[str] = None) -> Optional[Stock]:
    """
    Fetch fresh data for a stock and update the cache.

    Args:
        db: Database session
        ticker: Stock symbol
        sector: Sector classification
        sub_sector: Sub-sector classification

    Returns:
        Updated Stock model or None if fetch failed
    """
    data = await fetch_stock_data(ticker)
    if not data:
        return None

    # Check if stock exists in DB
    result = await db.execute(select(Stock).where(Stock.ticker == ticker))
    stock = result.scalar_one_or_none()

    if stock:
        # Update existing record
        for key, value in data.items():
            if key != "ticker":
                setattr(stock, key, value)
        stock.sector = sector
        stock.sub_sector = sub_sector
        stock.last_updated = datetime.now()
    else:
        # Create new record
        stock = Stock(
            ticker=ticker,
            name=data["name"],
            sector=sector,
            sub_sector=sub_sector,
            market_cap=data["market_cap"],
            price=data["price"],
            ma_50=data["ma_50"],
            ma_200=data["ma_200"],
            avg_volume=data["avg_volume"],
            current_volume=data["current_volume"],
            price_vs_ma50=data["price_vs_ma50"],
            volume_vs_avg=data["volume_vs_avg"],
        )
        db.add(stock)

    await db.commit()
    await db.refresh(stock)
    return stock


async def is_cache_stale(db: AsyncSession, ticker: str) -> bool:
    """Check if cached data for a stock is older than the configured cache duration."""
    result = await db.execute(select(Stock).where(Stock.ticker == ticker))
    stock = result.scalar_one_or_none()

    if not stock or not stock.last_updated:
        return True

    cache_expiry = datetime.now() - timedelta(hours=settings.stock_cache_hours)
    return stock.last_updated < cache_expiry


async def get_stock_from_cache(db: AsyncSession, ticker: str) -> Optional[Stock]:
    """Get stock data from cache."""
    result = await db.execute(select(Stock).where(Stock.ticker == ticker))
    return result.scalar_one_or_none()


async def refresh_all_stocks(db: AsyncSession, progress_callback=None) -> dict:
    """
    Refresh data for all stocks in the universe.

    Args:
        db: Database session
        progress_callback: Optional callback function(current, total) for progress updates

    Returns:
        Dictionary with success/failure counts
    """
    universe = _load_stock_universe()
    total = len(universe)
    success = 0
    failed = []

    for i, stock_info in enumerate(universe):
        ticker = stock_info["ticker"]
        sector = stock_info["sector"]
        sub_sector = stock_info.get("sub_sector")

        try:
            result = await update_stock_cache(db, ticker, sector, sub_sector)
            if result:
                success += 1
            else:
                failed.append(ticker)
        except Exception as e:
            print(f"Error updating {ticker}: {e}")
            failed.append(ticker)

        if progress_callback:
            progress_callback(i + 1, total)

    return {
        "total": total,
        "success": success,
        "failed": len(failed),
        "failed_tickers": failed,
    }


def get_universe_info() -> list[dict]:
    """Get basic info about all stocks in the universe (from JSON, no API calls)."""
    return _load_stock_universe()
