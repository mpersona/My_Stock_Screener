"""
News aggregation API endpoints.

Fetches and filters news from RSS feeds of industry sources.
"""
from fastapi import APIRouter, Query
from typing import Optional

from app.core.config import settings
from app.services.news_fetcher import (
    fetch_all_news,
    fetch_news_from_source,
    get_available_sources,
    clear_cache,
)

router = APIRouter()


@router.get("/feed")
async def get_news_feed(
    source: Optional[str] = Query(default=None, description="Filter by news source name"),
    keyword: Optional[str] = Query(default=None, description="Filter by keyword in title/summary"),
    limit: int = Query(default=20, le=100, description="Maximum articles to return"),
):
    """
    Get aggregated news from RSS feeds.

    Fetches news from Defense News, The Robot Report, and other configured sources.
    Articles are scored for relevance based on keywords like 'contract', 'expansion', etc.

    **Parameters:**
    - `source`: Filter to only show articles from a specific source
    - `keyword`: Filter to only show articles containing this keyword
    - `limit`: Maximum number of articles to return (default: 20)

    **Returns:**
    Articles sorted by relevance score, with most relevant/recent first.
    """
    if source:
        # Fetch from specific source only
        articles = await fetch_news_from_source(source, limit)
    else:
        # Fetch from all sources
        articles = await fetch_all_news(
            filter_keyword=keyword,
            limit=limit,
        )

    return {
        "articles": articles,
        "count": len(articles),
        "sources": [s["name"] for s in get_available_sources()],
    }


@router.get("/sources")
async def get_news_sources():
    """
    Get list of available news sources.

    Returns the configured RSS feed sources and the keywords used for relevance scoring.
    """
    return {
        "sources": get_available_sources(),
        "relevance_keywords": settings.news_keywords,
    }


@router.post("/cache/clear")
async def clear_news_cache():
    """
    Clear the news cache to force a fresh fetch.

    News is cached for 1 hour by default. Use this endpoint to force immediate refresh.
    """
    clear_cache()
    return {"message": "News cache cleared"}


@router.get("/search")
async def search_news(
    query: str = Query(..., min_length=2, description="Search query"),
    limit: int = Query(default=20, le=100, description="Maximum results"),
):
    """
    Search news articles by keyword.

    Searches both title and summary of all cached articles.
    """
    articles = await fetch_all_news(
        filter_keyword=query,
        limit=limit,
    )

    return {
        "query": query,
        "articles": articles,
        "count": len(articles),
    }
