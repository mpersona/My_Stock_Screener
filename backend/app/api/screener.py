"""
Screener API endpoints.

Provides endpoints for running stock screens with various filters.
"""
from fastapi import APIRouter, Depends, Query, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from app.core.database import get_db
from app.core.config import settings
from app.services.screener import run_screen, get_cached_stocks, get_cache_stats, ensure_cache_populated
from app.services.yahoo_finance import get_universe_info, refresh_all_stocks

router = APIRouter()


@router.get("/scan")
async def scan_stocks(
    min_market_cap: float = Query(default=settings.min_market_cap, description="Minimum market cap in USD"),
    max_market_cap: float = Query(default=settings.max_market_cap, description="Maximum market cap in USD"),
    sectors: Optional[str] = Query(default=None, description="Comma-separated list of sectors"),
    above_ma50: Optional[bool] = Query(default=None, description="Filter: price above 50-day MA"),
    above_ma200: Optional[bool] = Query(default=None, description="Filter: price above 200-day MA"),
    above_avg_volume: Optional[bool] = Query(default=None, description="Filter: volume above average"),
    limit: int = Query(default=10, le=50, description="Maximum results to return"),
    db: AsyncSession = Depends(get_db),
):
    """
    Run a stock screening scan with the specified filters.

    Returns a list of stocks matching the criteria, sorted by relevance score.

    **Filters:**
    - `min_market_cap` / `max_market_cap`: Market cap range in USD (default: 1B-10B)
    - `sectors`: Comma-separated list of sectors (e.g., "Defense,Automation")
    - `above_ma50`: Only stocks trading above their 50-day moving average
    - `above_ma200`: Only stocks trading above their 200-day moving average
    - `above_avg_volume`: Only stocks with volume above 20-day average
    """
    # Parse sectors from comma-separated string
    sector_list = sectors.split(",") if sectors else None

    results = await run_screen(
        db=db,
        min_market_cap=min_market_cap,
        max_market_cap=max_market_cap,
        sectors=sector_list,
        above_ma50=above_ma50,
        above_ma200=above_ma200,
        above_avg_volume=above_avg_volume,
        limit=limit,
    )

    return results


@router.get("/universe")
async def get_stock_universe():
    """
    Get all stocks in the screening universe.

    Returns the full list of stocks available for screening (from the pre-defined JSON file).
    This does not require any API calls - it just returns the stock list.
    """
    stocks = get_universe_info()
    return {
        "stocks": stocks,
        "count": len(stocks),
    }


@router.get("/cached")
async def get_cached_stock_data(
    sectors: Optional[str] = Query(default=None, description="Comma-separated list of sectors"),
    db: AsyncSession = Depends(get_db),
):
    """
    Get all cached stock data from the database.

    This returns stocks that have been fetched and cached, with their full data.
    """
    sector_list = sectors.split(",") if sectors else None
    stocks = await get_cached_stocks(db, sector_list)
    return {
        "stocks": stocks,
        "count": len(stocks),
    }


@router.get("/cache/stats")
async def get_cache_statistics(
    db: AsyncSession = Depends(get_db),
):
    """
    Get statistics about the stock data cache.

    Shows when data was last updated, counts by sector, etc.
    """
    return await get_cache_stats(db)


@router.post("/cache/refresh")
async def refresh_cache(
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    """
    Refresh all stock data from Yahoo Finance.

    This operation runs in the background as it may take several minutes.
    Check `/cache/stats` to monitor progress.
    """
    # For now, run synchronously (background tasks with async DB is complex)
    # In production, you'd want to use Celery or similar
    result = await refresh_all_stocks(db)
    return {
        "message": "Cache refresh completed",
        "result": result,
    }


@router.post("/cache/initialize")
async def initialize_cache(
    db: AsyncSession = Depends(get_db),
):
    """
    Initialize the cache if empty.

    Fetches data for all stocks in the universe. Only runs if cache is empty.
    """
    result = await ensure_cache_populated(db)
    return result


@router.get("/filters")
async def get_available_filters():
    """
    Get available filter options for the screener.

    Returns lists of valid values for each filter field.
    Use this to populate filter dropdowns in the UI.
    """
    # Get unique sectors from universe
    universe = get_universe_info()
    sectors = sorted(set(stock["sector"] for stock in universe))
    sub_sectors = sorted(set(stock.get("sub_sector", "") for stock in universe if stock.get("sub_sector")))

    return {
        "sectors": sectors,
        "sub_sectors": sub_sectors,
        "market_cap": {
            "min": 100_000_000,       # 100M
            "max": 100_000_000_000,   # 100B
            "default_min": settings.min_market_cap,
            "default_max": settings.max_market_cap,
            "presets": [
                {"label": "Small Cap", "min": 100_000_000, "max": 1_000_000_000},
                {"label": "Mid Cap (Default)", "min": 1_000_000_000, "max": 10_000_000_000},
                {"label": "Large Cap", "min": 10_000_000_000, "max": 100_000_000_000},
            ],
        },
        "technical_filters": [
            {"id": "above_ma50", "label": "Price above 50-day MA"},
            {"id": "above_ma200", "label": "Price above 200-day MA"},
            {"id": "above_avg_volume", "label": "Volume above average"},
        ],
    }
