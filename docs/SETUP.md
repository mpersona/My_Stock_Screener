# Stock Screener - Setup Guide

This guide will help you set up and run the Stock Screener application locally.

## Prerequisites

Make sure you have the following installed:

- **Python 3.11+** - [Download Python](https://www.python.org/downloads/)
- **Node.js 18+** - [Download Node.js](https://nodejs.org/)
- **Git** (optional) - For version control

To check if they're installed, open a terminal and run:
```bash
python --version
node --version
npm --version
```

## Project Structure

```
My_Stock_Screener/
├── backend/          # Python FastAPI server
│   ├── app/          # Application code
│   ├── requirements.txt
│   └── run.py        # Start the server
├── frontend/         # React TypeScript app
│   ├── src/          # Source code
│   └── package.json
├── data/             # SQLite database (created automatically)
└── docs/             # Documentation
```

## Step 1: Set Up the Backend

Open a terminal and navigate to the backend folder:

```bash
cd C:\Users\mpers\My_Stock_Screener\backend
```

### Create a Virtual Environment (Recommended)

```bash
# Create virtual environment
python -m venv venv

# Activate it (Windows)
venv\Scripts\activate

# Activate it (Mac/Linux)
source venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Start the Backend Server

```bash
python run.py
```

You should see:
```
Starting Stock Screener API...
API docs will be available at: http://localhost:8000/docs
Press CTRL+C to stop the server
```

**Test it:** Open http://localhost:8000/docs in your browser. You should see the API documentation.

## Step 2: Set Up the Frontend

Open a **new terminal** (keep the backend running) and navigate to the frontend folder:

```bash
cd C:\Users\mpers\My_Stock_Screener\frontend
```

### Install Dependencies

```bash
npm install
```

### Start the Development Server

```bash
npm run dev
```

You should see:
```
  VITE v5.x.x  ready in xxx ms

  ➜  Local:   http://localhost:5173/
```

**Open the app:** Go to http://localhost:5173 in your browser.

## Step 3: Using the Application

### First Time Setup

1. **Initialize the Cache**:
   - On the Dashboard, click "Initialize Cache"
   - This fetches stock data from Yahoo Finance
   - It may take a few minutes (100+ stocks to fetch)

2. **Run Your First Screen**:
   - Select filters (market cap, sectors, technical indicators)
   - Click "Run Screener"
   - View results in the table

### Features

- **Screener**: Filter stocks by market cap, sector, and technical indicators
- **Watchlist**: Add stocks to track, with notes and price targets
- **News**: View aggregated news from defense and robotics sources
- **Export**: Download your watchlist as CSV

## Troubleshooting

### Backend won't start

1. Make sure you're in the `backend` folder
2. Check if virtual environment is activated
3. Verify all dependencies are installed: `pip install -r requirements.txt`

### Frontend won't start

1. Make sure you're in the `frontend` folder
2. Delete `node_modules` and reinstall:
   ```bash
   rm -rf node_modules
   npm install
   ```

### "No stocks found" after screening

1. Click "Initialize Cache" first to fetch stock data
2. Try broader filters (larger market cap range, all sectors)
3. Check the backend terminal for errors

### API errors in the frontend

1. Make sure the backend is running on http://localhost:8000
2. Check the backend terminal for error messages
3. The Vite proxy should forward `/api` requests to the backend

## Development Tips

### Backend (Python/FastAPI)

- API documentation: http://localhost:8000/docs
- Test endpoints directly in the docs UI
- Changes auto-reload when you save files

### Frontend (React/TypeScript)

- Changes auto-reload in the browser
- Check browser console for errors (F12 → Console)
- TypeScript will show errors in your editor

## Common Commands

```bash
# Backend
cd backend
python run.py                    # Start server
pip install <package>            # Add new package
pip freeze > requirements.txt    # Update requirements

# Frontend
cd frontend
npm run dev                      # Start dev server
npm run build                    # Build for production
npm install <package>            # Add new package
```

## Next Steps

Once you have the MVP working, Phase 2 features include:
- AI-powered news analysis
- Automated weekly screening
- Email/push notifications
- Social media monitoring

See the concept document for the full roadmap.
