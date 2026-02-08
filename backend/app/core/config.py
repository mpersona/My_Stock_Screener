"""
Application configuration settings.

This module contains all configuration values for the Stock Screener application.
Settings can be overridden using environment variables or a .env file.
"""
from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    """Application settings with sensible defaults."""

    # Application
    app_name: str = "Stock Screener"
    debug: bool = True

    # API
    api_prefix: str = "/api"

    # Database - SQLite file in the data directory
    database_url: str = "sqlite+aiosqlite:///./data/screener.db"

    # Screening defaults (in EUR, but we use USD for US stocks)
    min_market_cap: float = 1_000_000_000   # 1 Billion
    max_market_cap: float = 10_000_000_000  # 10 Billion

    # Target sectors for screening
    target_sectors: list[str] = [
        "Defense",
        "Aerospace",
        "Automation",
        "Robotics",
        "Electronics",
        "Machinery",
        "Industrial"
    ]

    # News RSS feed sources
    news_feeds: dict[str, str] = {
        "Defense News": "https://www.defensenews.com/arc/outboundfeeds/rss/?outputType=xml",
        "The Robot Report": "https://www.therobotreport.com/feed/",
        "Robotics Business Review": "https://www.roboticsbusinessreview.com/feed/",
    }

    # News keywords for filtering
    news_keywords: list[str] = [
        "contract",
        "award",
        "expansion",
        "acquisition",
        "partnership",
        "earnings",
        "quarterly",
        "revenue",
        "growth",
        "order",
        "deal"
    ]

    # Cache settings
    stock_cache_hours: int = 24  # Refresh stock data after 24 hours
    news_cache_minutes: int = 60  # Refresh news after 1 hour

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# Global settings instance
settings = Settings()
