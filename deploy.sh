#!/bin/bash

# Natural Language Driven Stock Selection System Deployment Script
# Usage: ./deploy.sh [dev|prod]

set -e

# Default environment is development
ENVIRONMENT=${1:-dev}

echo "🚀 Starting stock selection system deployment (Environment: $ENVIRONMENT)"

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed, please install Docker first"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed, please install Docker Compose first"
    exit 1
fi

# Create necessary directories
echo "📁 Creating data directories..."
mkdir -p data
mkdir -p logs

# Copy environment variable configuration file
if [ ! -f .env ]; then
    echo "📝 Creating environment variable configuration file..."
    cp .env.example .env
    echo "⚠️  Please edit the .env file to configure necessary environment variables"
fi

# Select docker-compose file based on environment
if [ "$ENVIRONMENT" = "prod" ]; then
    COMPOSE_FILE="docker-compose.prod.yml"
    echo "🏭 Production environment deployment"
else
    COMPOSE_FILE="docker-compose.yml"
    echo "🛠️  Development environment deployment"
fi

# Check if configuration file exists
if [ ! -f "$COMPOSE_FILE" ]; then
    echo "❌ Configuration file $COMPOSE_FILE does not exist"
    exit 1
fi

# Build images
echo "🔧 Building Docker images..."
docker-compose -f $COMPOSE_FILE build --no-cache

# Start services
echo "🚀 Starting services..."
docker-compose -f $COMPOSE_FILE up -d

# Wait for services to start
echo "⏳ Waiting for services to start..."
sleep 10

# Check service status
echo "🔍 Checking service status..."
docker-compose -f $COMPOSE_FILE ps

# Check backend health status
echo "🏥 Checking backend health status..."
for i in {1..30}; do
    if curl -f http://localhost:8000/health > /dev/null 2>&1; then
        echo "✅ Backend service started successfully"
        break
    fi
    echo "Waiting for backend service to start... ($i/30)"
    sleep 2
done

# Check if frontend is accessible
echo "🌐 Checking frontend service..."
if curl -f http://localhost:3000 > /dev/null 2>&1; then
    echo "✅ Frontend service started successfully"
else
    echo "⚠️  Frontend service may still be starting up"
fi

# Display access URLs
echo ""
echo "🎉 Deployment completed!"
echo "📊 Frontend URL: http://localhost:3000"
echo "🔧 API Documentation: http://localhost:8000/docs"
echo "🔍 ClickHouse: http://localhost:8123"
echo ""
echo "📋 Common commands:"
echo "  View logs: docker-compose -f $COMPOSE_FILE logs -f"
echo "  Stop services: docker-compose -f $COMPOSE_FILE down"
echo "  Restart services: docker-compose -f $COMPOSE_FILE restart"
echo "  Clean data: docker-compose -f $COMPOSE_FILE down -v"
echo ""
echo "📖 For more information, please check README.md"