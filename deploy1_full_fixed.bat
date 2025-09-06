@echo off
setlocal EnableExtensions EnableDelayedExpansion

REM =============================================================
REM  Stock Selection System Deployment Script (Windows Version)
REM  Usage:  deploy1.bat [dev|prod]
REM =============================================================

REM ---- 1) Resolve environment (default: dev)
if "%~1"=="" (
    set "ENVIRONMENT=dev"
) else (
    set "ENVIRONMENT=%~1"
)

echo Starting stock selection system deployment (Environment: %ENVIRONMENT%)
echo.

REM ---- 2) Require Docker
docker --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker is not installed or not in PATH. Please install Docker Desktop first.
    goto :end_fail
)

REM ---- 3) Detect docker compose command (prefer v2: "docker compose")
set "DC="
docker compose version >nul 2>&1
if errorlevel 1 (
    docker-compose --version >nul 2>&1
    if errorlevel 1 (
        echo [ERROR] Docker Compose not found. Install Docker Desktop (includes Compose v2) or docker-compose.
        goto :end_fail
    ) else (
        set "DC=docker-compose"
    )
) else (
    set "DC=docker compose"
)

REM ---- 4) Choose compose file
set "COMPOSE_FILE=docker-compose.yml"
if /i "%ENVIRONMENT%"=="dev" (
    if exist "docker-compose.dev.yml" set "COMPOSE_FILE=docker-compose.dev.yml"
) else if /i "%ENVIRONMENT%"=="prod" (
    if exist "docker-compose.prod.yml" set "COMPOSE_FILE=docker-compose.prod.yml"
)

if not exist "%COMPOSE_FILE%" (
    echo [ERROR] Compose file "%COMPOSE_FILE%" not found in current directory.
    goto :end_fail
)

REM ---- 5) Ensure .env
if not exist ".env" (
    if exist ".env.example" (
        echo Creating .env from .env.example ...
        copy /y ".env.example" ".env" >nul
    ) else (
        echo [WARN] .env not found and .env.example not present. Continuing without it.
    )
)

REM ---- 6) Create data dirs (safe if already exist)
echo Creating data directories...
mkdir data 2>nul
mkdir logs 2>nul

REM ---- 7) Pull and start
echo Bringing services up with "%COMPOSE_FILE%"...
%DC% -f "%COMPOSE_FILE%" pull
if errorlevel 1 (
    echo [WARN] Pull failed or skipped. Continuing...
)
%DC% -f "%COMPOSE_FILE%" up -d --remove-orphans
if errorlevel 1 (
    echo [ERROR] Failed to start services.
    goto :end_fail
)

REM ---- 8) Optional health checks (curl required)
where curl >nul 2>&1
if not errorlevel 1 (
    echo.
    echo Checking API service...
    curl -fsS http://localhost:8000/health >nul 2>&1
    if errorlevel 1 (
        echo [WARN] API may still be starting. Re-check later if needed.
    ) else (
        echo API is healthy.
    )

    echo Checking frontend service...
    curl -fsS http://localhost:3000 >nul 2>&1
    if errorlevel 1 (
        echo [WARN] Frontend may still be starting.
    ) else (
        echo Frontend is reachable.
    )
) else (
    echo.
    echo [INFO] curl not found. Skipping HTTP health checks.
)

echo.
echo Deployment completed.
echo.
echo Endpoints (if enabled by your compose file):
echo   Frontend:      http://localhost:3000
echo   API:           http://localhost:8000
echo   API Docs:      http://localhost:8000/docs
echo.

echo Common commands:
echo   View logs:   %DC% -f "%COMPOSE_FILE%" logs -f
echo   Stop:        %DC% -f "%COMPOSE_FILE%" down
echo   Restart:     %DC% -f "%COMPOSE_FILE%" restart
echo   Clean data:  %DC% -f "%COMPOSE_FILE%" down -v

goto :eof

:end_fail
echo.
echo Deployment failed.
exit /b 1
