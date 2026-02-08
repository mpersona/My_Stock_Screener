@echo off
echo ========================================
echo    Starting My Stock Screener
echo ========================================
echo.

:: Check and install backend dependencies
echo Checking backend dependencies...
cd /d %~dp0backend
pip install -r requirements.txt -q

:: Check and install frontend dependencies
echo Checking frontend dependencies...
cd /d %~dp0frontend
call npm install --silent 2>nul

:: Go back to root
cd /d %~dp0

:: Start Backend in new terminal
echo Starting Backend (FastAPI)...
start "Stock Screener - Backend" cmd /k "cd /d %~dp0backend && python run.py"

:: Wait a moment for backend to initialize
timeout /t 3 /nobreak > nul

:: Start Frontend in new terminal
echo Starting Frontend (React)...
start "Stock Screener - Frontend" cmd /k "cd /d %~dp0frontend && npm run dev"

echo.
echo ========================================
echo    Both servers are starting!
echo ========================================
echo.
echo Backend:  http://localhost:8000/docs
echo Frontend: http://localhost:5173
echo.
echo Close the terminal windows to stop the servers.
pause
