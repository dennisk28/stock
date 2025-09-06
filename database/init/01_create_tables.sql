-- 创建数据库
CREATE DATABASE IF NOT EXISTS stock_db;

-- 使用数据库
USE stock_db;

-- 日K线数据表
CREATE TABLE IF NOT EXISTS daily_kline (
    stock_code String,
    date Date,
    open Float64,
    high Float64,
    low Float64,
    close Float64,
    volume UInt64,
    amount Float64,
    -- 基础技术指标
    ma5 Nullable(Float64),
    ma10 Nullable(Float64),
    ma20 Nullable(Float64),
    ma60 Nullable(Float64),
    ema12 Nullable(Float64),
    ema26 Nullable(Float64),
    -- 动量指标
    rsi Nullable(Float64),
    macd Nullable(Float64),
    macd_signal Nullable(Float64),
    macd_histogram Nullable(Float64),
    -- KDJ指标
    k_value Nullable(Float64),
    d_value Nullable(Float64),
    j_value Nullable(Float64),
    -- 布林带
    bb_upper Nullable(Float64),
    bb_middle Nullable(Float64),
    bb_lower Nullable(Float64),
    -- 波动率指标
    atr Nullable(Float64),
    volatility Nullable(Float64),
    -- 成交量指标
    obv Nullable(Float64),
    volume_ma5 Nullable(Float64),
    volume_ma20 Nullable(Float64),
    -- 其他指标
    sar Nullable(Float64),
    williams_r Nullable(Float64),
    cci Nullable(Float64),
    -- 元数据
    created_at DateTime DEFAULT now(),
    updated_at DateTime DEFAULT now()
) ENGINE = MergeTree()
ORDER BY (stock_code, date)
PARTITION BY toYYYYMM(date)
SETTINGS index_granularity = 8192;

-- 分钟K线数据表
CREATE TABLE IF NOT EXISTS minute_kline (
    stock_code String,
    datetime DateTime,
    open Float64,
    high Float64,
    low Float64,
    close Float64,
    volume UInt64,
    amount Float64,
    -- 短期移动平均
    ma5 Nullable(Float64),
    ma15 Nullable(Float64),
    ma30 Nullable(Float64),
    -- 元数据
    created_at DateTime DEFAULT now()
) ENGINE = MergeTree()
ORDER BY (stock_code, datetime)
PARTITION BY toYYYYMMDD(datetime)
SETTINGS index_granularity = 8192;

-- 股票基本信息表
CREATE TABLE IF NOT EXISTS stock_info (
    stock_code String,
    stock_name String,
    market String,  -- 'SH' or 'SZ'
    sector String,  -- 行业
    industry String,  -- 子行业
    list_date Date,  -- 上市日期
    is_active UInt8 DEFAULT 1,  -- 是否活跃
    created_at DateTime DEFAULT now(),
    updated_at DateTime DEFAULT now()
) ENGINE = ReplacingMergeTree(updated_at)
ORDER BY stock_code
SETTINGS index_granularity = 8192;

-- 自定义指标配置表
CREATE TABLE IF NOT EXISTS custom_indicators (
    id UInt64,
    name String,
    formula String,
    parameters String,  -- JSON格式的参数
    description String,
    created_by String,
    created_at DateTime DEFAULT now(),
    is_active UInt8 DEFAULT 1
) ENGINE = ReplacingMergeTree(created_at)
ORDER BY id
SETTINGS index_granularity = 8192;

-- 查询日志表
CREATE TABLE IF NOT EXISTS query_logs (
    id UInt64,
    query_text String,
    query_type String,  -- 'natural_language', 'sql', 'pattern_match'
    parsed_conditions String,  -- JSON格式
    execution_time_ms UInt32,
    result_count UInt32,
    user_id String,
    created_at DateTime DEFAULT now()
) ENGINE = MergeTree()
ORDER BY created_at
PARTITION BY toYYYYMMDD(created_at)
TTL created_at + INTERVAL 90 DAY
SETTINGS index_granularity = 8192;

-- 相似形态匹配结果表
CREATE TABLE IF NOT EXISTS pattern_matches (
    id UInt64,
    base_stock_code String,
    base_date Date,
    match_stock_code String,
    match_date Date,
    similarity_score Float64,
    pattern_type String,  -- K线形态类型
    match_algorithm String,  -- 匹配算法
    created_at DateTime DEFAULT now()
) ENGINE = MergeTree()
ORDER BY (base_stock_code, base_date, similarity_score DESC)
SETTINGS index_granularity = 8192;

-- 创建索引优化查询性能
-- 为日K线表创建跳数索引
ALTER TABLE daily_kline ADD INDEX IF NOT EXISTS idx_date date TYPE minmax GRANULARITY 1;
ALTER TABLE daily_kline ADD INDEX IF NOT EXISTS idx_volume volume TYPE minmax GRANULARITY 3;
ALTER TABLE daily_kline ADD INDEX IF NOT EXISTS idx_amount amount TYPE minmax GRANULARITY 3;

-- 为分钟K线表创建跳数索引
ALTER TABLE minute_kline ADD INDEX IF NOT EXISTS idx_datetime datetime TYPE minmax GRANULARITY 1;
ALTER TABLE minute_kline ADD INDEX IF NOT EXISTS idx_volume_minute volume TYPE minmax GRANULARITY 3;