@echo off
setlocal enabledelayedexpansion

echo ============================================================
echo   Tool Management ^& Semantic Search API - Setup Script
echo ============================================================
echo.

echo [INFO] Checking prerequisites...

REM Check Docker
docker --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker is not installed. Please install Docker Desktop first.
    pause
    exit /b 1
)
echo [OK] Docker is installed

REM Check Docker Compose
docker-compose --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker Compose is not installed.
    pause
    exit /b 1
)
echo [OK] Docker Compose is installed

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed. Please install Python 3.9+ first.
    pause
    exit /b 1
)
for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo [OK] Python %PYTHON_VERSION% is installed

echo.
echo [INFO] Starting setup process...
echo.

REM Step 1: Start Docker containers
echo ================================================================
echo Step 1: Starting Docker containers
echo ================================================================

echo [INFO] Starting PostgreSQL and Qdrant containers...
docker-compose up -d

if errorlevel 1 (
    echo [ERROR] Failed to start Docker containers
    pause
    exit /b 1
)
echo [OK] Docker containers started

REM Wait for PostgreSQL
echo [INFO] Waiting for PostgreSQL to be ready...
timeout /t 5 /nobreak >nul

set RETRY_COUNT=0
set MAX_RETRIES=30

:wait_postgres
docker-compose exec -T postgres pg_isready -U tooluser -d toolsdb >nul 2>&1
if errorlevel 1 (
    set /a RETRY_COUNT+=1
    if !RETRY_COUNT! geq %MAX_RETRIES% (
        echo [ERROR] PostgreSQL failed to start
        pause
        exit /b 1
    )
    echo Waiting...
    timeout /t 1 /nobreak >nul
    goto wait_postgres
)

echo [OK] PostgreSQL is ready
echo.

REM Step 2: Create Python virtual environment
echo ================================================================
echo Step 2: Setting up Python environment
echo ================================================================

if not exist "venv" (
    echo [INFO] Creating virtual environment...
    python -m venv venv
    echo [OK] Virtual environment created
) else (
    echo [WARN] Virtual environment already exists
)

REM Activate virtual environment
echo [INFO] Activating virtual environment...
call venv\Scripts\activate.bat

REM Step 3: Install dependencies
echo.
echo ================================================================
echo Step 3: Installing Python dependencies
echo ================================================================

echo [INFO] Installing requirements (this may take a few minutes)...
python -m pip install --upgrade pip >nul 2>&1
python -m pip install -r requirements.txt

if errorlevel 1 (
    echo [ERROR] Failed to install dependencies
    pause
    exit /b 1
)
echo [OK] Dependencies installed successfully

echo.
echo ============================================================
echo   Setup Complete!
echo ============================================================
echo.
echo [OK] All components are ready!
echo.
echo Next steps:
echo.
echo 1. Start the FastAPI application:
echo    python main.py
echo.
echo 2. (Optional) In another terminal, seed the database:
echo    python seed_data.py
echo.
echo 3. Access the API:
echo    - API Documentation: http://localhost:8000/docs
echo    - Alternative Docs:  http://localhost:8000/redoc
echo    - Health Check:      http://localhost:8000/health
echo.
echo 4. Check running containers:
echo    docker-compose ps
echo.
echo 5. View logs:
echo    docker-compose logs -f
echo.
echo To stop the services:
echo    - Stop FastAPI: Press Ctrl+C
echo    - Stop Docker:  docker-compose down
echo.
echo ============================================================

pause