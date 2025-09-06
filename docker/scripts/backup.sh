#!/bin/bash

# 数据库备份脚本
# 用法: ./backup.sh [backup_name]

set -e

BACKUP_NAME=${1:-"backup_$(date +%Y%m%d_%H%M%S)"}
BACKUP_DIR="./backups"
CONTAINER_NAME="stock_clickhouse_prod"

echo "🗄️ 开始备份数据库..."

# 创建备份目录
mkdir -p $BACKUP_DIR

# 检查容器是否运行
if ! docker ps | grep -q $CONTAINER_NAME; then
    echo "❌ ClickHouse容器未运行"
    exit 1
fi

# 执行备份
echo "📦 备份数据库到: $BACKUP_DIR/$BACKUP_NAME.sql"
docker exec $CONTAINER_NAME clickhouse-client --query="BACKUP DATABASE stock_db TO File('$BACKUP_NAME.zip')" || {
    # 如果BACKUP命令不支持，使用传统方式
    echo "使用传统备份方式..."
    docker exec $CONTAINER_NAME clickhouse-client --query="
    SELECT 
        'INSERT INTO ' || table || ' VALUES ' || 
        arrayStringConcat(
            arrayMap(x -> toString(x), 
            groupArray(tuple(*))
            ), 
            ','
        ) || ';'
    FROM stock_db.daily_kline
    " > $BACKUP_DIR/$BACKUP_NAME.sql
}

# 压缩备份文件
echo "🗜️ 压缩备份文件..."
cd $BACKUP_DIR
tar -czf $BACKUP_NAME.tar.gz $BACKUP_NAME.sql
rm $BACKUP_NAME.sql
cd ..

echo "✅ 备份完成: $BACKUP_DIR/$BACKUP_NAME.tar.gz"

# 清理旧备份（保留最近7天）
echo "🧹 清理旧备份..."
find $BACKUP_DIR -name "backup_*.tar.gz" -mtime +7 -delete

echo "🎉 备份任务完成"