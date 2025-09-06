from typing import Optional, List, Tuple, Dict, Any
import pandas as pd
from datetime import datetime, date
from enum import Enum

class DataSource(str, Enum):
    FILE_SYSTEM = "file_system"
    API = "api"
    TUSHARE = "tushare"
    AKSHARE = "akshare"

class TimeFrame(str, Enum):
    DAILY = "daily"
    MINUTE = "minute"
    HOURLY = "hourly"

class StockData:
    def __init__(self, stock_code: str, data: pd.DataFrame, time_frame: TimeFrame):
        self.stock_code = stock_code
        self.data = data
        self.time_frame = time_frame
        self.validate_data()
    
    def validate_data(self):
        required_columns = ['open', 'high', 'low', 'close', 'volume']
        missing_cols = [col for col in required_columns if col not in self.data.columns]
        if missing_cols:
            raise ValueError(f"Missing required columns: {missing_cols}")
        
        if self.data.empty:
            raise ValueError("Stock data cannot be empty")

class QueryCondition:
    def __init__(self, 
                 indicator: str,
                 operator: str,  # '>', '<', '=', '>=', '<=', 'between', 'in'
                 value: Any,
                 time_range: Optional[Tuple[date, date]] = None):
        self.indicator = indicator
        self.operator = operator
        self.value = value
        self.time_range = time_range

class QueryConditions:
    def __init__(self):
        self.indicators: List[str] = []
        self.filters: List[QueryCondition] = []
        self.sort_by: Optional[str] = None
        self.sort_order: str = "desc"  # "asc" or "desc"
        self.limit: Optional[int] = None
        self.time_range: Optional[Tuple[date, date]] = None
        self.logic_operator: str = "AND"  # "AND" or "OR"

class StockResult:
    def __init__(self, stock_code: str, stock_name: str, 
                 match_score: float, indicators: Dict[str, float]):
        self.stock_code = stock_code
        self.stock_name = stock_name
        self.match_score = match_score
        self.indicators = indicators

class PatternMatch:
    def __init__(self, stock_code: str, date: date, 
                 similarity_score: float, pattern_data: List[Dict]):
        self.stock_code = stock_code
        self.date = date
        self.similarity_score = similarity_score
        self.pattern_data = pattern_data

class CustomIndicator:
    def __init__(self, name: str, formula: str, parameters: Dict[str, Any]):
        self.name = name
        self.formula = formula
        self.parameters = parameters
        
    def calculate(self, data: pd.DataFrame) -> pd.Series:
        # 这里实现自定义指标计算逻辑
        # 可以使用eval()安全执行公式，或者实现更复杂的解析器
        pass