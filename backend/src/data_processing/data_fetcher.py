from typing import Optional, List, Dict, Tuple
import pandas as pd
import numpy as np
from datetime import datetime, date
import os
import glob
import asyncio
import aiofiles
import requests
from abc import ABC, abstractmethod
from ..models import StockData, DataSource, TimeFrame

class BaseDataFetcher(ABC):
    """数据获取基类"""
    
    @abstractmethod
    async def fetch_daily_data(self, stock_code: str, 
                              start_date: Optional[date] = None,
                              end_date: Optional[date] = None) -> pd.DataFrame:
        pass
    
    @abstractmethod
    async def fetch_minute_data(self, stock_code: str, 
                               start_datetime: Optional[datetime] = None,
                               end_datetime: Optional[datetime] = None) -> pd.DataFrame:
        pass
    
    @abstractmethod
    async def get_stock_list(self) -> List[Dict[str, str]]:
        pass

class FileSystemDataFetcher(BaseDataFetcher):
    """文件系统数据获取器"""
    
    def __init__(self, data_root_path: str = "./data"):
        self.data_root_path = data_root_path
        
    async def fetch_daily_data(self, stock_code: str, 
                              start_date: Optional[date] = None,
                              end_date: Optional[date] = None) -> pd.DataFrame:
        """从CSV文件获取日K线数据"""
        file_path = os.path.join(self.data_root_path, f"{stock_code}.csv")
        
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Data file not found for stock {stock_code}")
        
        try:
            # 异步读取CSV文件
            df = pd.read_csv(file_path, parse_dates=['date'])
            
            # 确保数据格式正确
            required_columns = ['date', 'open', 'high', 'low', 'close', 'volume']
            missing_cols = [col for col in required_columns if col not in df.columns]
            if missing_cols:
                raise ValueError(f"Missing columns in {file_path}: {missing_cols}")
            
            # 按日期排序
            df = df.sort_values('date')
            
            # 过滤日期范围
            if start_date:
                df = df[df['date'] >= pd.Timestamp(start_date)]
            if end_date:
                df = df[df['date'] <= pd.Timestamp(end_date)]
            
            return df
            
        except Exception as e:
            raise Exception(f"Error reading data for stock {stock_code}: {str(e)}")
    
    async def fetch_minute_data(self, stock_code: str, 
                               start_datetime: Optional[datetime] = None,
                               end_datetime: Optional[datetime] = None) -> pd.DataFrame:
        """从CSV文件获取分钟K线数据"""
        file_path = os.path.join(self.data_root_path, "minute", f"{stock_code}_minute.csv")
        
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Minute data file not found for stock {stock_code}")
        
        try:
            df = pd.read_csv(file_path, parse_dates=['datetime'])
            df = df.sort_values('datetime')
            
            if start_datetime:
                df = df[df['datetime'] >= pd.Timestamp(start_datetime)]
            if end_datetime:
                df = df[df['datetime'] <= pd.Timestamp(end_datetime)]
            
            return df
            
        except Exception as e:
            raise Exception(f"Error reading minute data for stock {stock_code}: {str(e)}")
    
    async def get_stock_list(self) -> List[Dict[str, str]]:
        """获取可用股票列表"""
        csv_files = glob.glob(os.path.join(self.data_root_path, "*.csv"))
        stock_list = []
        
        for file_path in csv_files:
            stock_code = os.path.basename(file_path).replace('.csv', '')
            # 简单的股票代码验证
            if len(stock_code) == 6 and stock_code.isdigit():
                stock_list.append({
                    'stock_code': stock_code,
                    'stock_name': f'股票{stock_code}',  # 实际应用中需要从股票信息表获取
                    'market': 'SH' if stock_code.startswith('6') else 'SZ'
                })
        
        return stock_list

class APIDataFetcher(BaseDataFetcher):
    """API数据获取器（示例实现）"""
    
    def __init__(self, api_base_url: str, api_key: Optional[str] = None):
        self.api_base_url = api_base_url
        self.api_key = api_key
        self.session = requests.Session()
        if api_key:
            self.session.headers.update({'Authorization': f'Bearer {api_key}'})
    
    async def fetch_daily_data(self, stock_code: str, 
                              start_date: Optional[date] = None,
                              end_date: Optional[date] = None) -> pd.DataFrame:
        """从API获取日K线数据"""
        url = f"{self.api_base_url}/daily/{stock_code}"
        params = {}
        if start_date:
            params['start_date'] = start_date.isoformat()
        if end_date:
            params['end_date'] = end_date.isoformat()
        
        try:
            response = self.session.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            df = pd.DataFrame(data['data'])
            df['date'] = pd.to_datetime(df['date'])
            
            return df
            
        except Exception as e:
            raise Exception(f"Error fetching API data for stock {stock_code}: {str(e)}")
    
    async def fetch_minute_data(self, stock_code: str, 
                               start_datetime: Optional[datetime] = None,
                               end_datetime: Optional[datetime] = None) -> pd.DataFrame:
        """从API获取分钟K线数据"""
        url = f"{self.api_base_url}/minute/{stock_code}"
        params = {}
        if start_datetime:
            params['start_datetime'] = start_datetime.isoformat()
        if end_datetime:
            params['end_datetime'] = end_datetime.isoformat()
        
        try:
            response = self.session.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            df = pd.DataFrame(data['data'])
            df['datetime'] = pd.to_datetime(df['datetime'])
            
            return df
            
        except Exception as e:
            raise Exception(f"Error fetching minute API data for stock {stock_code}: {str(e)}")
    
    async def get_stock_list(self) -> List[Dict[str, str]]:
        """从API获取股票列表"""
        url = f"{self.api_base_url}/stocks"
        
        try:
            response = self.session.get(url)
            response.raise_for_status()
            
            data = response.json()
            return data['stocks']
            
        except Exception as e:
            raise Exception(f"Error fetching stock list from API: {str(e)}")

class DataFetcher:
    """数据获取器工厂类"""
    
    def __init__(self, config: Dict[str, any]):
        self.config = config
        self.fetchers = {}
        self._init_fetchers()
    
    def _init_fetchers(self):
        """初始化数据获取器"""
        if 'file_system' in self.config:
            self.fetchers[DataSource.FILE_SYSTEM] = FileSystemDataFetcher(
                self.config['file_system']['data_path']
            )
        
        if 'api' in self.config:
            self.fetchers[DataSource.API] = APIDataFetcher(
                self.config['api']['base_url'],
                self.config['api'].get('api_key')
            )
    
    async def fetch_data(self, source: DataSource, stock_code: str, 
                        time_frame: TimeFrame, **kwargs) -> StockData:
        """统一数据获取接口"""
        if source not in self.fetchers:
            raise ValueError(f"Data source {source} not configured")
        
        fetcher = self.fetchers[source]
        
        if time_frame == TimeFrame.DAILY:
            df = await fetcher.fetch_daily_data(stock_code, **kwargs)
        elif time_frame == TimeFrame.MINUTE:
            df = await fetcher.fetch_minute_data(stock_code, **kwargs)
        else:
            raise ValueError(f"Unsupported time frame: {time_frame}")
        
        return StockData(stock_code, df, time_frame)
    
    async def get_stock_list(self, source: DataSource) -> List[Dict[str, str]]:
        """获取股票列表"""
        if source not in self.fetchers:
            raise ValueError(f"Data source {source} not configured")
        
        return await self.fetchers[source].get_stock_list()