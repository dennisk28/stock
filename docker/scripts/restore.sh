#!/bin/bash

# 数据库恢复脚本
# 用法: ./restore.sh <backup_file>

set -e

if [ $# -eq 0 ]; then
    echo "❌ 请提供备份文件路径"
    echo "用法: ./restore.sh <backup_file>"
    exit 1
fi

BACKUP_FILE=$1
CONTAINER_NAME="stock_clickhouse_prod"
TEMP_DIR="/tmp/clickhouse_restore"

echo "🔄 开始恢复数据库..."

# 检查备份文件是否存在
if [ ! -f "$BACKUP_FILE" ]; then
    echo "❌ 备份文件不存在: $BACKUP_FILE"
    exit 1
fi

# 检查容器是否运行
if ! docker ps | grep -q $CONTAINER_NAME; then
    echo "❌ ClickHouse容器未运行"
    exit 1
fi

# 创建临时目录
mkdir -p $TEMP_DIR

# 解压备份文件
echo "📦 解压备份文件..."
cd $TEMP_DIR
tar -xzf $BACKUP_FILE

# 获取SQL文件名
SQL_FILE=$(ls *.sql | head -n 1)

if [ -z "$SQL_FILE" ]; then
    echo "❌ 备份文件中未找到SQL文件"
    exit 1
fi

# 确认恢复操作
echo "⚠️  此操作将覆盖现有数据，是否继续？(y/N)"
read -r response
if [[ ! "$response" =~ ^[Yy]$ ]]; then
    echo "❌ 取消恢复操作"
    exit 0
fi

# 执行恢复
echo "🔄 执行数据恢复..."
docker cp $SQL_FILE $CONTAINER_NAME:/tmp/restore.sql
docker exec $CONTAINER_NAME clickhouse-client --multiquery < /tmp/restore.sql

# 清理临时文件
echo "🧹 清理临时文件..."
rm -rf $TEMP_DIR
docker exec $CONTAINER_NAME rm -f /tmp/restore.sql

echo "✅ 数据恢复完成"