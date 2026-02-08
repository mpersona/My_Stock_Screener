# My Stock Screener - Project Context

## Overview
AI-powered Stock Screener for Automation, Robotics & Defense sectors.
Replaces manual 45-minute weekly screening with automated solution.

## Current Status: Phase 1 MVP Development

## Tech Stack
- **Backend**: Python 3.11+, FastAPI, SQLAlchemy
- **Frontend**: React 18+, TypeScript, Vite, Tailwind CSS
- **Database**: SQLite (async with aiosqlite)
- **Data Source**: Yahoo Finance (yfinance library)
- **Deployment**: Local development

## Project Structure
```
My_Stock_Screener/
├── backend/
│   ├── app/
│   │   ├── api/         # FastAPI route handlers
│   │   ├── core/        # Config, database setup
│   │   ├── models/      # SQLAlchemy models
│   │   ├── services/    # Business logic
│   │   └── data/        # Stock universe JSON
│   ├── requirements.txt
│   └── run.py           # Server startup
├── frontend/            # React TypeScript app
├── data/                # SQLite database file
└── docs/                # Documentation
```

## Running the Application

### Backend
```bash
cd backend
pip install -r requirements.txt
python run.py
# API at http://localhost:8000/docs
```

### Frontend
```bash
cd frontend
npm install
npm run dev
# UI at http://localhost:5173
```

## Key Endpoints
- `GET /api/screener/scan` - Run stock screening
- `GET /api/watchlist` - Get watchlist
- `POST /api/watchlist` - Add to watchlist
- `GET /api/news/feed` - Get news articles

## Screening Criteria
- Market Cap: $1B - $10B (mid-cap)
- Sectors: Defense, Automation, Robotics, Electronics
- Technical: Price vs 50-day MA, Volume vs average

## Coding Conventions
- Python: Type hints, async/await, PEP 8
- TypeScript: Strict mode, functional components
- API: RESTful design, Pydantic validation
