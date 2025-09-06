from typing import Optional, List, Dict, Any
import pandas as pd
import numpy as np
from datetime import datetime, date
from clickhouse_driver import Client
from clickhouse_driver.errors import Error as ClickHouseError
import asyncio
from concurrent.futures import ThreadPoolExecutor
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ClickHouseStorage:
    """ClickHouse数据存储器"""
    
    def __init__(self, host: str = 'localhost', port: int = 9000, 
                 database: str = 'stock_db', user: str = 'default',
                 password: str = '', **kwargs):
        self.host = host
        self.port = port
        self.database = database
        self.user = user
        self.password = password
        self.kwargs = kwargs
        self.client = None
        self.executor = ThreadPoolExecutor(max_workers=5)
    
    def _get_client(self):
        """获取ClickHouse客户端连接"""
        if not self.client:
            try:
                self.client = Client(
                    host=self.host,
                    port=self.port,
                    database=self.database,
                    user=self.user,
                    password=self.password,
                    **self.kwargs
                )
                # 测试连接
                self.client.execute('SELECT 1')
                logger.info(f"Connected to ClickHouse at {self.host}:{self.port}")
            except Exception as e:
                logger.error(f"Failed to connect to ClickHouse: {e}")
                raise
        return self.client
    
    async def save_daily_data(self, df: pd.DataFrame, stock_code: str) -> bool:
        """保存日K线数据"""
        try:
            client = self._get_client()
            
            # 准备数据
            df = df.copy()
            df['stock_code'] = stock_code
            df['created_at'] = datetime.now()
            df['updated_at'] = datetime.now()
            
            # 确保日期格式正确
            if 'date' in df.columns:
                df['date'] = pd.to_datetime(df['date']).dt.date
            
            # 填充空值
            numeric_columns = [
                'ma5', 'ma10', 'ma20', 'ma60', 'ema12', 'ema26',
                'rsi', 'macd', 'macd_signal', 'macd_histogram',
                'k_value', 'd_value', 'j_value',
                'bb_upper', 'bb_middle', 'bb_lower',
                'atr', 'volatility', 'obv', 'volume_ma5', 'volume_ma20',
                'sar', 'williams_r', 'cci'
            ]
            for col in numeric_columns:
                if col in df.columns:
                    df[col] = df[col].astype('float64')
                else:
                    df[col] = None
            
            # 转换为记录格式
            records = df.to_dict('records')
            
            # 异步执行插入
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(
                self.executor,
                self._insert_daily_data,
                client, records
            )
            
            logger.info(f"Saved {len(records)} daily records for stock {stock_code}")
            return True
            
        except Exception as e:
            logger.error(f"Error saving daily data for stock {stock_code}: {e}")
            return False
    
    def _insert_daily_data(self, client: Client, records: List[Dict]):
        """实际执行日K线数据插入"""
        # 使用REPLACE语句避免重复数据
        sql = """
        INSERT INTO daily_kline (
            stock_code, date, open, high, low, close, volume, amount,
            ma5, ma10, ma20, ma60, ema12, ema26,
            rsi, macd, macd_signal, macd_histogram,
            k_value, d_value, j_value,
            bb_upper, bb_middle, bb_lower,
            atr, volatility, obv, volume_ma5, volume_ma20,
            sar, williams_r, cci, created_at, updated_at
        ) VALUES
        """
        
        client.execute(sql, records)
    
    async def save_minute_data(self, df: pd.DataFrame, stock_code: str) -> bool:
        """保存分钟K线数据"""
        try:
            client = self._get_client()
            
            # 准备数据
            df = df.copy()
            df['stock_code'] = stock_code
            df['created_at'] = datetime.now()
            
            # 确保时间格式正确
            if 'datetime' in df.columns:
                df['datetime'] = pd.to_datetime(df['datetime'])
            
            # 填充技术指标字段
            indicator_columns = ['ma5', 'ma15', 'ma30']
            for col in indicator_columns:
                if col not in df.columns:
                    df[col] = None
            
            records = df.to_dict('records')
            
            # 异步执行插入
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(
                self.executor,
                self._insert_minute_data,
                client, records
            )
            
            logger.info(f"Saved {len(records)} minute records for stock {stock_code}")
            return True
            
        except Exception as e:
            logger.error(f"Error saving minute data for stock {stock_code}: {e}")
            return False
    
    def _insert_minute_data(self, client: Client, records: List[Dict]):
        """实际执行分钟K线数据插入"""
        sql = """
        INSERT INTO minute_kline (
            stock_code, datetime, open, high, low, close, volume, amount,
            ma5, ma15, ma30, created_at
        ) VALUES
        """
        client.execute(sql, records)
    
    async def save_stock_info(self, stock_info: List[Dict[str, Any]]) -> bool:
        """保存股票基本信息"""
        try:
            client = self._get_client()
            
            # 准备数据
            for info in stock_info:
                info['created_at'] = datetime.now()
                info['updated_at'] = datetime.now()
                if 'is_active' not in info:
                    info['is_active'] = 1
                if 'list_date' in info and isinstance(info['list_date'], str):
                    info['list_date'] = pd.to_datetime(info['list_date']).date()
            
            # 异步执行插入
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(
                self.executor,
                self._insert_stock_info,
                client, stock_info
            )
            
            logger.info(f"Saved {len(stock_info)} stock info records")
            return True
            
        except Exception as e:
            logger.error(f"Error saving stock info: {e}")
            return False
    
    def _insert_stock_info(self, client: Client, records: List[Dict]):
        """实际执行股票信息插入"""
        sql = """
        INSERT INTO stock_info (
            stock_code, stock_name, market, sector, industry, 
            list_date, is_active, created_at, updated_at
        ) VALUES
        """
        client.execute(sql, records)
    
    async def query_data(self, sql: str, params: Optional[Dict] = None) -> pd.DataFrame:
        """执行查询并返回DataFrame"""
        try:
            client = self._get_client()
            
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                self.executor,
                client.execute,
                sql, params or {}
            )
            
            # 获取列名
            columns = [col[0] for col in client.execute("DESCRIBE TABLE (" + sql + ")")]
            
            # 转换为DataFrame
            df = pd.DataFrame(result, columns=columns)
            
            return df
            
        except Exception as e:
            logger.error(f"Error executing query: {e}")
            raise
    
    async def get_latest_date(self, stock_code: Optional[str] = None) -> Optional[date]:
        """获取最新的数据日期"""
        try:
            where_clause = f"WHERE stock_code = '{stock_code}'" if stock_code else ""
            sql = f"SELECT max(date) as latest_date FROM daily_kline {where_clause}"
            
            result = await self.query_data(sql)
            if not result.empty and result.iloc[0]['latest_date'] is not None:
                return result.iloc[0]['latest_date']
            return None
            
        except Exception as e:
            logger.error(f"Error getting latest date: {e}")
            return None
    
    async def get_stock_data(self, stock_code: str, 
                           start_date: Optional[date] = None,
                           end_date: Optional[date] = None,
                           limit: Optional[int] = None) -> pd.DataFrame:
        """获取股票数据"""
        try:
            sql = "SELECT * FROM daily_kline WHERE stock_code = %(stock_code)s"
            params = {'stock_code': stock_code}
            
            if start_date:
                sql += " AND date >= %(start_date)s"
                params['start_date'] = start_date
            
            if end_date:
                sql += " AND date <= %(end_date)s"
                params['end_date'] = end_date
            
            sql += " ORDER BY date DESC"
            
            if limit:
                sql += f" LIMIT {limit}"
            
            return await self.query_data(sql, params)
            
        except Exception as e:
            logger.error(f"Error getting stock data for {stock_code}: {e}")
            return pd.DataFrame()
    
    async def search_stocks(self, conditions: str, 
                          limit: Optional[int] = 100) -> pd.DataFrame:
        """根据条件搜索股票"""
        try:
            # 构建基础查询
            sql = f"""
            SELECT 
                dk.stock_code,
                si.stock_name,
                dk.date,
                dk.close,
                dk.volume,
                dk.ma5, dk.ma20, dk.rsi, dk.macd,
                dk.volatility
            FROM daily_kline dk
            LEFT JOIN stock_info si ON dk.stock_code = si.stock_code
            WHERE {conditions}
            ORDER BY dk.date DESC, dk.stock_code
            """
            
            if limit:
                sql += f" LIMIT {limit}"
            
            return await self.query_data(sql)
            
        except Exception as e:
            logger.error(f"Error searching stocks: {e}")
            return pd.DataFrame()
    
    async def save_query_log(self, query_text: str, query_type: str,
                           parsed_conditions: str, execution_time_ms: int,
                           result_count: int, user_id: str = 'anonymous') -> bool:
        """保存查询日志"""
        try:
            client = self._get_client()
            
            record = {
                'id': int(datetime.now().timestamp() * 1000000),  # 微秒时间戳作为ID
                'query_text': query_text,
                'query_type': query_type,
                'parsed_conditions': parsed_conditions,
                'execution_time_ms': execution_time_ms,
                'result_count': result_count,
                'user_id': user_id,
                'created_at': datetime.now()
            }
            
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(
                self.executor,
                self._insert_query_log,
                client, record
            )
            
            return True
            
        except Exception as e:
            logger.error(f"Error saving query log: {e}")
            return False
    
    def _insert_query_log(self, client: Client, record: Dict):
        """实际执行查询日志插入"""
        sql = """
        INSERT INTO query_logs (
            id, query_text, query_type, parsed_conditions,
            execution_time_ms, result_count, user_id, created_at
        ) VALUES
        """
        client.execute(sql, [record])
    
    async def close(self):
        """关闭连接"""
        if self.client:
            self.client.disconnect()
            self.client = None
        
        if self.executor:
            self.executor.shutdown(wait=True)