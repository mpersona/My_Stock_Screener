@echo off
echo Stopping Stock Screener servers...

:: Kill Python (backend)
taskkill /f /im python.exe 2>nul
if %errorlevel%==0 (
    echo Backend stopped.
) else (
    echo Backend was not running.
)

:: Kill Node (frontend)
taskkill /f /im node.exe 2>nul
if %errorlevel%==0 (
    echo Frontend stopped.
) else (
    echo Frontend was not running.
)

echo.
echo All servers stopped.
pause
