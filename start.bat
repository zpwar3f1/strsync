@echo off
setlocal
cd /d "%~dp0"

echo ============================================================
echo  STRSync - one-click demo
echo ============================================================

where python >nul 2>nul
if errorlevel 1 (
    echo.
    echo Python is not installed or not on PATH.
    echo Install Python 3.10+ from https://www.python.org/downloads/
    pause
    exit /b 1
)

if not exist .venv (
    echo Creating virtual environment in .venv ...
    python -m venv .venv
    if errorlevel 1 ( pause & exit /b 1 )
)

call ".venv\Scripts\activate.bat"

echo.
echo Installing dependencies ...
python -m pip install --quiet --upgrade pip
python -m pip install --quiet -r requirements.txt

echo.
echo Generating mock iCal feeds ...
python scripts\seed_data.py

echo.
echo ============================================================
echo  Running STRSync (4 properties, 12 iCal feeds)
echo ============================================================
python scripts\run_sync.py

echo.
echo ============================================================
echo  Done. Notion update payloads in data\notion\
echo ============================================================
pause
