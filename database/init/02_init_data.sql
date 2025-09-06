-- 初始化股票基本信息数据（示例数据）
USE stock_db;

INSERT INTO stock_info (stock_code, stock_name, market, sector, industry, list_date) VALUES
('000001', '平安银行', 'SZ', '金融', '银行', '1991-04-03'),
('000002', '万科A', 'SZ', '房地产', '房地产开发', '1991-01-29'),
('000858', '五粮液', 'SZ', '食品饮料', '白酒', '1998-04-27'),
('600000', '浦发银行', 'SH', '金融', '银行', '1999-11-10'),
('600036', '招商银行', 'SH', '金融', '银行', '2002-04-09'),
('600519', '贵州茅台', 'SH', '食品饮料', '白酒', '2001-08-27'),
('000858', '五粮液', 'SZ', '食品饮料', '白酒', '1998-04-27'),
('002415', '海康威视', 'SZ', '电子', '安防设备', '2010-05-28'),
('300059', '东方财富', 'SZ', '金融', '证券', '2010-03-19'),
('300750', '宁德时代', 'SZ', '电子', '电池', '2018-06-11');

-- 创建常用的数据查询视图
-- 最近交易日视图
CREATE VIEW IF NOT EXISTS latest_trading_day AS
SELECT 
    stock_code,
    date,
    open,
    high,
    low,
    close,
    volume,
    amount,
    (high - low) / close * 100 as daily_volatility,
    close / ma20 - 1 as ma20_deviation,
    rsi,
    macd
FROM daily_kline
WHERE date = (SELECT max(date) FROM daily_kline);

-- 技术指标汇总视图
CREATE VIEW IF NOT EXISTS indicator_summary AS
SELECT 
    stock_code,
    date,
    close,
    ma5,
    ma20,
    ma60,
    rsi,
    macd,
    k_value as kdj_k,
    d_value as kdj_d,
    atr,
    volatility,
    CASE 
        WHEN close > ma5 AND ma5 > ma20 AND ma20 > ma60 THEN '多头排列'
        WHEN close < ma5 AND ma5 < ma20 AND ma20 < ma60 THEN '空头排列'
        ELSE '盘整'
    END as ma_trend,
    CASE 
        WHEN rsi > 70 THEN '超买'
        WHEN rsi < 30 THEN '超卖'
        ELSE '正常'
    END as rsi_status,
    CASE 
        WHEN macd > 0 AND macd_signal > 0 AND macd > macd_signal THEN '强势上涨'
        WHEN macd > 0 AND macd_signal > 0 AND macd < macd_signal THEN '弱势上涨'
        WHEN macd < 0 AND macd_signal < 0 AND macd > macd_signal THEN '弱势下跌'
        WHEN macd < 0 AND macd_signal < 0 AND macd < macd_signal THEN '强势下跌'
        ELSE '震荡'
    END as macd_status
FROM daily_kline
WHERE date >= today() - INTERVAL 1 YEAR;

-- 涨跌幅计算函数（存储过程替代）
-- 因为ClickHouse不支持存储过程，我们创建一个物化视图来实时计算涨跌幅
CREATE MATERIALIZED VIEW IF NOT EXISTS daily_returns_mv
ENGINE = MergeTree()
ORDER BY (stock_code, date)
AS SELECT 
    stock_code,
    date,
    close,
    lagInFrame(close, 1) OVER (PARTITION BY stock_code ORDER BY date) as prev_close,
    (close - lagInFrame(close, 1) OVER (PARTITION BY stock_code ORDER BY date)) / 
    lagInFrame(close, 1) OVER (PARTITION BY stock_code ORDER BY date) * 100 as daily_return,
    (high - low) / close * 100 as daily_volatility_pct
FROM daily_kline;