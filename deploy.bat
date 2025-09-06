@echo off
REM Natural Language Driven Stock Selection System Deployment Script (Windows Version)
REM Usage: deploy.bat [dev|prod]

setlocal

REM Default environment is development
if "%1"=="" (
    set ENVIRONMENT=dev
) else (
    set ENVIRONMENT=%1
)

echo "🚀 Starting stock selection system deployment (Environment: %ENVIRONMENT%)"

REM Check if Docker is installed
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo "❌ Docker is not installed, please install Docker Desktop first"
    pause
    exit /b 1
)

docker-compose --version >nul 2>&1
if %errorlevel% neq 0 (
    echo "❌ Docker Compose is not installed, please install Docker Compose first"
    pause
    exit /b 1
)

REM Create necessary directories
echo "📁 Creating data directories..."
if not exist data mkdir data
if not exist logs mkdir logs

REM Copy environment variable configuration file
if not exist .env (
    echo "📝 Creating environment variable configuration file..."
    copy .env.example .env
    echo "⚠️  Please edit the .env file to configure necessary environment variables"
)

REM Select docker-compose file based on environment
if "%ENVIRONMENT%"=="prod" (
    set COMPOSE_FILE=docker-compose.prod.yml
    echo "🏭 Production environment deployment"
) else (
    set COMPOSE_FILE=docker-compose.yml
    echo "🛠️  Development environment deployment"
)

REM Check if configuration file exists
if not exist %COMPOSE_FILE% (
    echo "❌ Configuration file %COMPOSE_FILE% does not exist"
    pause
    exit /b 1
)

REM Build images
echo "🔧 Building Docker images..."
docker-compose -f %COMPOSE_FILE% build --no-cache

REM Start services
echo "🚀 Starting services..."
docker-compose -f %COMPOSE_FILE% up -d

REM Wait for services to start
echo "⏳ Waiting for services to start..."
timeout /t 10 /nobreak

REM Check service status
echo "🔍 Checking service status..."
docker-compose -f %COMPOSE_FILE% ps

REM Check backend health status
echo "🏥 Checking backend health status..."
for /l %%i in (1,1,30) do (
    curl -f http://localhost:8000/health >nul 2>&1
    if %errorlevel% equ 0 (
        echo "✅ Backend service started successfully"
        goto :frontend_check
    )
    echo Waiting for backend service to start... (%%i/30)
    timeout /t 2 /nobreak
)

:frontend_check
REM Check if frontend is accessible
echo "🌐 Checking frontend service..."
curl -f http://localhost:3000 >nul 2>&1
if %errorlevel% equ 0 (
    echo "✅ Frontend service started successfully"
) else (
    echo "⚠️  Frontend service may still be starting up"
)

REM Display access URLs
echo.
echo "🎉 Deployment completed!"
echo "📊 Frontend URL: http://localhost:3000"
echo "🔧 API Documentation: http://localhost:8000/docs"
echo "🔍 ClickHouse: http://localhost:8123"
echo.
echo "📋 Common commands:"
echo   "View logs: docker-compose -f %COMPOSE_FILE% logs -f"
echo "  Stop services: docker-compose -f %COMPOSE_FILE% down"
echo "  Restart services: docker-compose -f %COMPOSE_FILE% restart"
echo "  Clean data: docker-compose -f %COMPOSE_FILE% down -v"
echo.
echo "📖 For more information, please check README.md"

pause