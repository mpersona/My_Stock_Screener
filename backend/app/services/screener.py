"""
Stock screening service.

Implements the core screening logic to filter stocks based on:
- Market capitalization
- Sector
- Technical indicators (price vs moving averages, volume)
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_
from typing import Optional
from datetime import datetime, timedelta

from app.models.stock import Stock
from app.core.config import settings
from app.services.yahoo_finance import get_universe_info, is_cache_stale, update_stock_cache


async def run_screen(
    db: AsyncSession,
    min_market_cap: float = None,
    max_market_cap: float = None,
    sectors: list[str] = None,
    above_ma50: Optional[bool] = None,
    above_ma200: Optional[bool] = None,
    above_avg_volume: Optional[bool] = None,
    limit: int = 10,
    refresh_stale: bool = True,
) -> dict:
    """
    Run a stock screening scan with the specified filters.

    Args:
        db: Database session
        min_market_cap: Minimum market cap (default: settings.min_market_cap)
        max_market_cap: Maximum market cap (default: settings.max_market_cap)
        sectors: List of sectors to include (default: all target sectors)
        above_ma50: If True, only stocks above 50-day MA; if False, only below
        above_ma200: If True, only stocks above 200-day MA; if False, only below
        above_avg_volume: If True, only stocks with volume above average
        limit: Maximum number of results to return
        refresh_stale: Whether to refresh stale cache entries

    Returns:
        Dictionary with filter info, results, and metadata
    """
    # Apply defaults
    min_cap = min_market_cap if min_market_cap is not None else settings.min_market_cap
    max_cap = max_market_cap if max_market_cap is not None else settings.max_market_cap
    target_sectors = sectors if sectors else settings.target_sectors

    # Build query conditions
    conditions = []

    # Market cap filter
    conditions.append(Stock.market_cap >= min_cap)
    conditions.append(Stock.market_cap <= max_cap)

    # Sector filter
    if target_sectors:
        conditions.append(Stock.sector.in_(target_sectors))

    # Technical filters
    if above_ma50 is True:
        conditions.append(Stock.price_vs_ma50 > 0)
    elif above_ma50 is False:
        conditions.append(Stock.price_vs_ma50 < 0)

    if above_ma200 is True:
        conditions.append(Stock.ma_200.isnot(None))
        conditions.append(Stock.price > Stock.ma_200)
    elif above_ma200 is False:
        conditions.append(Stock.ma_200.isnot(None))
        conditions.append(Stock.price < Stock.ma_200)

    if above_avg_volume is True:
        conditions.append(Stock.volume_vs_avg > 0)
    elif above_avg_volume is False:
        conditions.append(Stock.volume_vs_avg < 0)

    # Execute query
    query = select(Stock).where(and_(*conditions)).order_by(Stock.price_vs_ma50.desc()).limit(limit)
    result = await db.execute(query)
    stocks = result.scalars().all()

    # Calculate scores for ranking
    results = []
    for stock in stocks:
        score = _calculate_score(stock)
        stock_dict = stock.to_dict()
        stock_dict["score"] = score
        results.append(stock_dict)

    # Sort by score descending
    results.sort(key=lambda x: x["score"], reverse=True)

    return {
        "filters": {
            "min_market_cap": min_cap,
            "max_market_cap": max_cap,
            "sectors": target_sectors,
            "above_ma50": above_ma50,
            "above_ma200": above_ma200,
            "above_avg_volume": above_avg_volume,
        },
        "results": results[:limit],
        "count": len(results),
        "timestamp": datetime.now().isoformat(),
    }


def _calculate_score(stock: Stock) -> float:
    """
    Calculate a screening score for a stock.

    Scoring factors:
    - Price above 50-day MA (positive contribution)
    - Price above 200-day MA (positive contribution)
    - Volume above average (positive contribution)
    - Market cap in ideal range (slight bonus)

    Returns:
        Score from 0-100
    """
    score = 50.0  # Base score

    # Price vs 50-day MA (max 20 points)
    if stock.price_vs_ma50 is not None:
        if stock.price_vs_ma50 > 0:
            # Above MA: up to 20 points for being up to 10% above
            score += min(20, stock.price_vs_ma50 * 2)
        else:
            # Below MA: penalty
            score += max(-20, stock.price_vs_ma50)

    # Price vs 200-day MA (max 15 points)
    if stock.ma_200 and stock.price:
        pct_vs_200 = ((stock.price - stock.ma_200) / stock.ma_200) * 100
        if pct_vs_200 > 0:
            score += min(15, pct_vs_200)
        else:
            score += max(-15, pct_vs_200 * 0.5)

    # Volume vs average (max 15 points)
    if stock.volume_vs_avg is not None:
        if stock.volume_vs_avg > 0:
            # Above average volume is good (shows interest)
            score += min(15, stock.volume_vs_avg * 0.15)
        # Below average volume: no penalty, just no bonus

    # Ensure score is within bounds
    return max(0, min(100, score))


async def get_cached_stocks(db: AsyncSession, sectors: list[str] = None) -> list[dict]:
    """
    Get all stocks from cache, optionally filtered by sector.
    """
    if sectors:
        query = select(Stock).where(Stock.sector.in_(sectors))
    else:
        query = select(Stock)

    result = await db.execute(query)
    stocks = result.scalars().all()
    return [stock.to_dict() for stock in stocks]


async def get_cache_stats(db: AsyncSession) -> dict:
    """Get statistics about the stock cache."""
    result = await db.execute(select(Stock))
    stocks = result.scalars().all()

    if not stocks:
        return {
            "total_stocks": 0,
            "last_updated": None,
            "sectors": {},
        }

    # Count by sector
    sector_counts = {}
    oldest_update = None
    newest_update = None

    for stock in stocks:
        sector_counts[stock.sector] = sector_counts.get(stock.sector, 0) + 1
        if stock.last_updated:
            if oldest_update is None or stock.last_updated < oldest_update:
                oldest_update = stock.last_updated
            if newest_update is None or stock.last_updated > newest_update:
                newest_update = stock.last_updated

    return {
        "total_stocks": len(stocks),
        "oldest_update": oldest_update.isoformat() if oldest_update else None,
        "newest_update": newest_update.isoformat() if newest_update else None,
        "sectors": sector_counts,
    }


async def ensure_cache_populated(db: AsyncSession) -> dict:
    """
    Ensure the cache has data. If empty, populate from universe.

    Returns stats about the cache operation.
    """
    result = await db.execute(select(Stock).limit(1))
    if result.scalar_one_or_none():
        return {"action": "none", "message": "Cache already populated"}

    # Cache is empty, populate it
    universe = get_universe_info()
    populated = 0

    for stock_info in universe:
        ticker = stock_info["ticker"]
        sector = stock_info["sector"]
        sub_sector = stock_info.get("sub_sector")

        try:
            result = await update_stock_cache(db, ticker, sector, sub_sector)
            if result:
                populated += 1
                print(f"Cached {ticker} ({populated}/{len(universe)})")
        except Exception as e:
            print(f"Failed to cache {ticker}: {e}")

    return {
        "action": "populated",
        "total": len(universe),
        "populated": populated,
    }
