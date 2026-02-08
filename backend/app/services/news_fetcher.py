"""
News aggregation service.

Fetches and filters news from RSS feeds of defense, robotics, and automation sources.
"""
import feedparser
import httpx
from datetime import datetime, timedelta
from typing import Optional
from dataclasses import dataclass
import asyncio
from concurrent.futures import ThreadPoolExecutor
import re

from app.core.config import settings


# Thread pool for blocking feedparser calls
_executor = ThreadPoolExecutor(max_workers=3)

# Simple in-memory cache for news
_news_cache: dict = {}
_cache_timestamp: Optional[datetime] = None


@dataclass
class NewsArticle:
    """Represents a news article from an RSS feed."""
    title: str
    link: str
    source: str
    published: Optional[datetime]
    summary: str
    relevance_score: int = 0

    def to_dict(self) -> dict:
        return {
            "title": self.title,
            "link": self.link,
            "source": self.source,
            "published": self.published.isoformat() if self.published else None,
            "summary": self.summary,
            "relevance_score": self.relevance_score,
        }


def _parse_feed_sync(url: str, source_name: str) -> list[NewsArticle]:
    """
    Parse an RSS feed and return list of articles (synchronous).
    """
    try:
        feed = feedparser.parse(url)
        articles = []

        for entry in feed.entries[:20]:  # Limit to 20 most recent per feed
            # Parse published date
            published = None
            if hasattr(entry, 'published_parsed') and entry.published_parsed:
                try:
                    published = datetime(*entry.published_parsed[:6])
                except:
                    pass

            # Get summary/description
            summary = ""
            if hasattr(entry, 'summary'):
                summary = entry.summary
            elif hasattr(entry, 'description'):
                summary = entry.description

            # Clean HTML from summary
            summary = re.sub(r'<[^>]+>', '', summary)[:500]

            article = NewsArticle(
                title=entry.get('title', 'No Title'),
                link=entry.get('link', ''),
                source=source_name,
                published=published,
                summary=summary,
            )

            articles.append(article)

        return articles
    except Exception as e:
        print(f"Error parsing feed {source_name}: {e}")
        return []


async def _parse_feed_async(url: str, source_name: str) -> list[NewsArticle]:
    """Async wrapper for feed parsing."""
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(_executor, _parse_feed_sync, url, source_name)


def _calculate_relevance(article: NewsArticle, keywords: list[str] = None) -> int:
    """
    Calculate relevance score for an article based on keywords.

    Score is 0-100 based on:
    - Keyword matches in title (weighted more heavily)
    - Keyword matches in summary
    - Recency of article
    """
    if keywords is None:
        keywords = settings.news_keywords

    score = 0
    text_lower = (article.title + " " + article.summary).lower()
    title_lower = article.title.lower()

    # Keyword matching
    for keyword in keywords:
        keyword_lower = keyword.lower()
        if keyword_lower in title_lower:
            score += 15  # Title match worth more
        elif keyword_lower in text_lower:
            score += 5

    # Recency bonus (articles from last 24 hours get boost)
    if article.published:
        hours_ago = (datetime.now() - article.published).total_seconds() / 3600
        if hours_ago < 24:
            score += 20
        elif hours_ago < 72:
            score += 10
        elif hours_ago < 168:  # 1 week
            score += 5

    # Cap at 100
    return min(100, score)


async def fetch_all_news(
    sources: dict[str, str] = None,
    keywords: list[str] = None,
    filter_keyword: str = None,
    limit: int = 50,
) -> list[dict]:
    """
    Fetch news from all configured RSS sources.

    Args:
        sources: Dictionary of source name -> URL (default: from settings)
        keywords: Keywords for relevance scoring (default: from settings)
        filter_keyword: If provided, only return articles containing this keyword
        limit: Maximum number of articles to return

    Returns:
        List of news articles sorted by relevance score
    """
    global _news_cache, _cache_timestamp

    if sources is None:
        sources = settings.news_feeds

    if keywords is None:
        keywords = settings.news_keywords

    # Check cache
    cache_valid = (
        _cache_timestamp is not None and
        (datetime.now() - _cache_timestamp).total_seconds() < settings.news_cache_minutes * 60
    )

    if not cache_valid:
        # Fetch from all sources in parallel
        tasks = [
            _parse_feed_async(url, name)
            for name, url in sources.items()
        ]
        results = await asyncio.gather(*tasks)

        # Flatten results
        all_articles = []
        for articles in results:
            all_articles.extend(articles)

        # Calculate relevance scores
        for article in all_articles:
            article.relevance_score = _calculate_relevance(article, keywords)

        # Sort by relevance, then by date
        all_articles.sort(
            key=lambda x: (x.relevance_score, x.published or datetime.min),
            reverse=True
        )

        # Update cache
        _news_cache = {
            "articles": all_articles,
            "fetched_at": datetime.now(),
        }
        _cache_timestamp = datetime.now()
    else:
        all_articles = _news_cache.get("articles", [])

    # Apply keyword filter if specified
    if filter_keyword:
        filter_lower = filter_keyword.lower()
        all_articles = [
            a for a in all_articles
            if filter_lower in a.title.lower() or filter_lower in a.summary.lower()
        ]

    # Return as dictionaries, limited
    return [article.to_dict() for article in all_articles[:limit]]


async def fetch_news_from_source(source_name: str, limit: int = 20) -> list[dict]:
    """
    Fetch news from a specific source only.

    Args:
        source_name: Name of the source (must match key in settings.news_feeds)
        limit: Maximum number of articles

    Returns:
        List of news articles from that source
    """
    if source_name not in settings.news_feeds:
        return []

    url = settings.news_feeds[source_name]
    articles = await _parse_feed_async(url, source_name)

    # Calculate relevance
    for article in articles:
        article.relevance_score = _calculate_relevance(article)

    # Sort by relevance
    articles.sort(key=lambda x: x.relevance_score, reverse=True)

    return [a.to_dict() for a in articles[:limit]]


def get_available_sources() -> list[dict]:
    """Get list of available news sources."""
    return [
        {"name": name, "url": url}
        for name, url in settings.news_feeds.items()
    ]


def clear_cache():
    """Clear the news cache to force fresh fetch."""
    global _news_cache, _cache_timestamp
    _news_cache = {}
    _cache_timestamp = None
