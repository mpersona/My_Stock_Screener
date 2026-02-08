"""
Stock Screener API - Main Application

AI-powered Stock Screener for Automation, Robotics & Defense sectors.
This is the entry point for the FastAPI application.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.core.config import settings
from app.core.database import create_tables
from app.api import screener, watchlist, news


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events for the application."""
    # Startup: Create database tables
    await create_tables()
    print("Database tables created successfully")
    yield
    # Shutdown: Cleanup if needed
    print("Application shutting down")


# Create FastAPI application
app = FastAPI(
    title="Stock Screener API",
    description="""
    AI-powered Stock Screener for Automation, Robotics & Defense sectors.

    ## Features
    - **Screener**: Filter stocks by market cap, sector, and technical indicators
    - **Watchlist**: Track stocks with notes, triggers, and stop levels
    - **News**: Aggregated RSS feeds from industry sources

    ## Getting Started
    1. Use `/api/screener/scan` to run a screening scan
    2. Add interesting stocks to your watchlist via `/api/watchlist`
    3. Check `/api/news/feed` for latest industry news
    """,
    version="1.0.0",
    lifespan=lifespan,
)

# Configure CORS for frontend access
# Allows React dev server (localhost:3000 or :5173) to call the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",   # Create React App default
        "http://localhost:5173",   # Vite default
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(screener.router, prefix="/api/screener", tags=["Screener"])
app.include_router(watchlist.router, prefix="/api/watchlist", tags=["Watchlist"])
app.include_router(news.router, prefix="/api/news", tags=["News"])


@app.get("/", tags=["Health"])
async def root():
    """Root endpoint - API information."""
    return {
        "app": settings.app_name,
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
    }


@app.get("/api/health", tags=["Health"])
async def health_check():
    """Health check endpoint for monitoring."""
    return {"status": "healthy"}
