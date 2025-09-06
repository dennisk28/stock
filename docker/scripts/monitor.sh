#!/bin/bash

# 系统监控脚本
# 用法: ./monitor.sh

set -e

COMPOSE_FILE="docker-compose.yml"

if [ "$1" = "prod" ]; then
    COMPOSE_FILE="docker-compose.prod.yml"
fi

echo "📊 系统监控报告 - $(date)"
echo "================================"

# 检查服务状态
echo ""
echo "🔍 服务状态:"
docker-compose -f $COMPOSE_FILE ps

# 检查资源使用情况
echo ""
echo "💻 资源使用情况:"
docker stats --no-stream --format "table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.NetIO}}\t{{.BlockIO}}"

# 检查磁盘使用情况
echo ""
echo "💾 磁盘使用情况:"
df -h | grep -E "(Filesystem|/dev/)"

# 检查日志错误
echo ""
echo "🚨 最近的错误日志:"
docker-compose -f $COMPOSE_FILE logs --tail=50 | grep -i error | tail -10 || echo "无错误日志"

# 检查健康状态
echo ""
echo "🏥 健康检查:"

# 检查后端健康状态
if curl -f -s http://localhost:8000/health > /dev/null; then
    echo "✅ 后端服务: 正常"
else
    echo "❌ 后端服务: 异常"
fi

# 检查前端
if curl -f -s http://localhost:3000 > /dev/null; then
    echo "✅ 前端服务: 正常"
else
    echo "❌ 前端服务: 异常"
fi

# 检查ClickHouse
if docker exec stock_clickhouse clickhouse-client --query "SELECT 1" > /dev/null 2>&1; then
    echo "✅ ClickHouse: 正常"
else
    echo "❌ ClickHouse: 异常"
fi

# 数据库统计
echo ""
echo "📈 数据统计:"
STOCK_COUNT=$(docker exec stock_clickhouse clickhouse-client --query "SELECT count(DISTINCT stock_code) FROM stock_db.daily_kline" 2>/dev/null || echo "N/A")
DATA_COUNT=$(docker exec stock_clickhouse clickhouse-client --query "SELECT count() FROM stock_db.daily_kline" 2>/dev/null || echo "N/A")

echo "股票数量: $STOCK_COUNT"
echo "数据条数: $DATA_COUNT"

echo ""
echo "================================"
echo "✅ 监控完成"