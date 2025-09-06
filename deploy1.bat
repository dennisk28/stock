@echo off
setlocal EnableExtensions EnableDelayedExpansion

REM Natural Language Driven Stock Selection System Deployment Script (Windows Version)
REM Usage: deploy.bat [dev|prod]

REM Default environment is development
if "%~1"=="" (
    set "ENVIRONMENT=dev"
) else (
    set "ENVIRONMENT=%~1"
)

echo Starting stock selection system deployment (Environment: %ENVIRONMENT%)

REM Check Docker
docker --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker is not installed or not in PATH. Please install Docker Desktop first.
    goto :end_fail
)

REM Detect docker compose command (v2 uses "docker compose", v1 uses "docker-compose")
docker compose version >nul 2>&1
if errorlevel 1 (
    REM try docker-compose
    docker-compose --version >nul 2>&1
    if errorlevel 1 (
        echo [ERROR] Docker Compose is not installed (neither "docker compose" nor "docker-compose" found).
        echo         Install Docker Desktop (which includes Compose v2) or docker-compose.
        goto :end_fail
    )
    set "DC=docker-compose"
) else (
    set "DC=docker compose"
)

REM Create necessary directories
echo Creating data directories...
if not exist "data" mkdir "data"
if not exist "logs" mkdir "logs"

REM Copy environment variable configuration file
if not exist ".env" (
    echo Creating .env from .env.example ...
    copy /Y ".env.example" ".env" >nul
    echo Please edit the .env file to configure necessary environment variables.
)

REM Select docker compose file based on environment
if /I "%ENVIRONMENT%"=="prod" (
    set "COMPOSE_FILE=docker-compose.prod.yml"
    echo Using production compose file: %COMPOSE_FILE%
) else (
    set "COMPOSE_FILE=docker-compose.yml"
    echo Using development compose file: %COMPOSE_FILE%
)

REM Check if configuration file exists
if not exist "%COMPOSE_FILE%" (
    echo [ERROR] Configuration file "%COMPOSE_FILE%" does not exist.
    goto :end_fail
)

REM Build images
echo Building Docker images...
%DC% -f "%COMPOSE_FILE%" build --no-cache
if errorlevel 1 (
    echo [ERROR] Build failed.
    goto :end_fail
)

REM Start services
echo Starting services...
%DC% -f "%COMPOSE_FILE%" up -d
if errorlevel 1 (
    echo [ERROR] Failed to start services.
    goto :end_fail
)

REM Wait for services to start
echo Waiting for services to start...
timeout /t 10 /nobreak >nul

REM Check service status
echo Checking service status...
%DC% -f "%COMPOSE_FILE%" ps

REM Check backend health status (try up to 30 times)
echo Checking backend health status...
for /l %%i in (1,1,30) do (
    curl -fsS http://localhost:8000/health >nul 2>&1
    if not errorlevel 1 (
        echo Backend service started successfully.
        goto :frontend_check
    )
    echo Waiting for backend service to start... (%%i/30)
    timeout /t 2 /nobreak >nul
)

echo [WARN] Backend health endpoint did not become ready in time.

:frontend_check
REM Check if frontend is accessible
echo Checking frontend service...
curl -fsS http://localhost:3000 >nul 2>&1
if errorlevel 1 (
    echo [WARN] Frontend may still be starting up.
) else (
    echo Frontend service started successfully.
)

echo.
echo Deployment completed.
echo Frontend URL:       http://localhost:3000
echo API Documentation:  http://localhost:8000/docs
echo ClickHouse:         http://localhost:8123
echo.
echo Common commands:
echo   View logs:   %DC% -f "%COMPOSE_FILE%" logs -f
echo   Stop:        %DC% -f "%COMPOSE_FILE%" down
echo   Restart:     %DC% -f "%COMPOSE_FILE%" restart
echo   Clean data:  %DC% -f "%COMPOSE_FILE%" down -v
echo.
goto :eof

:end_fail
echo.
echo Deployment failed.
exit /b 1
