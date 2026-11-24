@echo off
setlocal
cd /d "%~dp0"

echo ============================================================
echo   Retina AI - Starting Application (Docker)
echo ============================================================
echo.

where docker >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker is not installed.
    echo Please install Docker Desktop from: https://www.docker.com/products/docker-desktop/
    pause
    exit /b 1
)

docker info >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker Desktop is not running.
    echo Please open Docker Desktop, wait until it says "Engine running", then run this file again.
    pause
    exit /b 1
)

echo Building and starting Retina AI (the first run takes a few minutes)...
docker compose up -d --build
if errorlevel 1 (
    echo.
    echo [ERROR] Failed to start Retina AI. Check the message above.
    pause
    exit /b 1
)

echo.
echo Waiting for Retina AI to be ready...
timeout /t 4 /nobreak >nul
start "" "http://localhost:6080"

echo.
echo ============================================================
echo   Retina AI is running!
echo   Browser URL : http://localhost:6080
echo   To stop     : docker compose down
echo ============================================================
pause
