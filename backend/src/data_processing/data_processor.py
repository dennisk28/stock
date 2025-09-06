from typing import Dict, List, Optional
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from ..models import StockData
from ..indicators import IndicatorManager

class DataProcessor:
    """数据处理器"""
    
    def __init__(self):
        self.indicator_manager = IndicatorManager()
    
    async def process_daily_data(self, stock_data: StockData) -> pd.DataFrame:
        """处理日K线数据，计算技术指标"""
        df = stock_data.data.copy()
        
        # 确保数据按日期排序
        df = df.sort_values('date').reset_index(drop=True)
        
        # 数据清洗
        df = self._clean_data(df)
        
        # 计算基础技术指标
        df = self._calculate_basic_indicators(df)
        
        # 计算高级技术指标
        df = self._calculate_advanced_indicators(df)
        
        return df
    
    async def process_minute_data(self, stock_data: StockData) -> pd.DataFrame:
        """处理分钟K线数据"""
        df = stock_data.data.copy()
        
        # 确保数据按时间排序
        df = df.sort_values('datetime').reset_index(drop=True)
        
        # 数据清洗
        df = self._clean_data(df)
        
        # 计算短期移动平均
        df['ma5'] = df['close'].rolling(window=5).mean()
        df['ma15'] = df['close'].rolling(window=15).mean()
        df['ma30'] = df['close'].rolling(window=30).mean()
        
        return df
    
    def _clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """数据清洗"""
        # 处理缺失值
        df = df.dropna(subset=['open', 'high', 'low', 'close', 'volume'])
        
        # 处理异常值：价格不能为0或负数
        df = df[(df[['open', 'high', 'low', 'close']] > 0).all(axis=1)]
        
        # 处理成交量异常
        df = df[df['volume'] >= 0]
        
        # 价格一致性检查
        df = df[(df['high'] >= df[['open', 'close']].max(axis=1)) & 
                (df['low'] <= df[['open', 'close']].min(axis=1))]
        
        # 如果有成交额字段，添加默认值
        if 'amount' not in df.columns:
            df['amount'] = df['close'] * df['volume']
        
        return df
    
    def _calculate_basic_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """计算基础技术指标"""
        # 移动平均线
        df['ma5'] = df['close'].rolling(window=5).mean()
        df['ma10'] = df['close'].rolling(window=10).mean()
        df['ma20'] = df['close'].rolling(window=20).mean()
        df['ma60'] = df['close'].rolling(window=60).mean()
        
        # 指数移动平均
        df['ema12'] = df['close'].ewm(span=12).mean()
        df['ema26'] = df['close'].ewm(span=26).mean()
        
        # 成交量移动平均
        df['volume_ma5'] = df['volume'].rolling(window=5).mean()
        df['volume_ma20'] = df['volume'].rolling(window=20).mean()
        
        return df
    
    def _calculate_advanced_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """计算高级技术指标"""
        # RSI
        df['rsi'] = self.indicator_manager.calculate_indicator('rsi', df, period=14)
        
        # MACD
        macd_data = self.indicator_manager.calculate_indicator('macd', df)
        df['macd'] = macd_data['macd']
        df['macd_signal'] = macd_data['signal']
        df['macd_histogram'] = macd_data['histogram']
        
        # KDJ
        kdj_data = self.indicator_manager.calculate_indicator('kdj', df)
        df['k_value'] = kdj_data['k']
        df['d_value'] = kdj_data['d']
        df['j_value'] = kdj_data['j']
        
        # 布林带
        bb_data = self.indicator_manager.calculate_indicator('bollinger_bands', df, period=20, std_dev=2)
        df['bb_upper'] = bb_data['upper']
        df['bb_middle'] = bb_data['middle']
        df['bb_lower'] = bb_data['lower']
        
        # ATR
        df['atr'] = self.indicator_manager.calculate_indicator('atr', df, period=14)
        
        # 波动率
        df['volatility'] = df['close'].rolling(window=20).std() / df['close'].rolling(window=20).mean()
        
        # OBV
        df['obv'] = self.indicator_manager.calculate_indicator('obv', df)
        
        # Williams %R
        df['williams_r'] = self.indicator_manager.calculate_indicator('williams_r', df, period=14)
        
        # CCI
        df['cci'] = self.indicator_manager.calculate_indicator('cci', df, period=14)
        
        # SAR
        df['sar'] = self.indicator_manager.calculate_indicator('sar', df)
        
        return df
    
    def calculate_custom_indicators(self, df: pd.DataFrame, 
                                  custom_indicators: List[Dict]) -> pd.DataFrame:
        """计算自定义指标"""
        for indicator in custom_indicators:
            try:
                result = self.indicator_manager.calculate_custom_indicator(
                    indicator['name'], 
                    df, 
                    indicator['formula'], 
                    indicator.get('parameters', {})
                )
                df[indicator['name']] = result
            except Exception as e:
                print(f"Error calculating custom indicator {indicator['name']}: {e}")
        
        return df
    
    def detect_patterns(self, df: pd.DataFrame) -> Dict[str, List[Dict]]:
        """检测K线形态"""
        patterns = {}
        
        # 锤子线
        patterns['hammer'] = self._detect_hammer(df)
        
        # 十字星
        patterns['doji'] = self._detect_doji(df)
        
        # 长阳线
        patterns['long_white'] = self._detect_long_white(df)
        
        # 长阴线
        patterns['long_black'] = self._detect_long_black(df)
        
        # 突破形态
        patterns['breakout'] = self._detect_breakout(df)
        
        return patterns
    
    def _detect_hammer(self, df: pd.DataFrame) -> List[Dict]:
        """检测锤子线形态"""
        hammers = []
        
        for i in range(1, len(df)):
            row = df.iloc[i]
            
            # 锤子线特征：下影线长，上影线短，实体小
            body_size = abs(row['close'] - row['open'])
            upper_shadow = row['high'] - max(row['open'], row['close'])
            lower_shadow = min(row['open'], row['close']) - row['low']
            total_range = row['high'] - row['low']
            
            if (total_range > 0 and 
                lower_shadow > 2 * body_size and 
                upper_shadow < body_size and
                lower_shadow > 0.6 * total_range):
                
                hammers.append({
                    'date': row['date'] if 'date' in df.columns else row['datetime'],
                    'pattern': 'hammer',
                    'strength': lower_shadow / total_range
                })
        
        return hammers
    
    def _detect_doji(self, df: pd.DataFrame) -> List[Dict]:
        """检测十字星形态"""
        dojis = []
        
        for i in range(len(df)):
            row = df.iloc[i]
            
            body_size = abs(row['close'] - row['open'])
            total_range = row['high'] - row['low']
            
            # 十字星特征：实体很小
            if total_range > 0 and body_size < 0.1 * total_range:
                dojis.append({
                    'date': row['date'] if 'date' in df.columns else row['datetime'],
                    'pattern': 'doji',
                    'strength': 1 - (body_size / total_range)
                })
        
        return dojis
    
    def _detect_long_white(self, df: pd.DataFrame) -> List[Dict]:
        """检测长阳线"""
        long_whites = []
        
        for i in range(len(df)):
            row = df.iloc[i]
            
            if row['close'] > row['open']:
                body_size = row['close'] - row['open']
                total_range = row['high'] - row['low']
                
                # 长阳线特征：阳线且实体占比大
                if total_range > 0 and body_size > 0.7 * total_range:
                    long_whites.append({
                        'date': row['date'] if 'date' in df.columns else row['datetime'],
                        'pattern': 'long_white',
                        'strength': body_size / total_range
                    })
        
        return long_whites
    
    def _detect_long_black(self, df: pd.DataFrame) -> List[Dict]:
        """检测长阴线"""
        long_blacks = []
        
        for i in range(len(df)):
            row = df.iloc[i]
            
            if row['close'] < row['open']:
                body_size = row['open'] - row['close']
                total_range = row['high'] - row['low']
                
                # 长阴线特征：阴线且实体占比大
                if total_range > 0 and body_size > 0.7 * total_range:
                    long_blacks.append({
                        'date': row['date'] if 'date' in df.columns else row['datetime'],
                        'pattern': 'long_black',
                        'strength': body_size / total_range
                    })
        
        return long_blacks
    
    def _detect_breakout(self, df: pd.DataFrame) -> List[Dict]:
        """检测突破形态"""
        breakouts = []
        
        # 需要至少20天数据来计算突破
        if len(df) < 20:
            return breakouts
        
        for i in range(20, len(df)):
            current = df.iloc[i]
            recent_high = df.iloc[i-20:i]['high'].max()
            recent_low = df.iloc[i-20:i]['low'].min()
            
            # 向上突破
            if current['close'] > recent_high and current['volume'] > df.iloc[i-5:i]['volume'].mean() * 1.5:
                breakouts.append({
                    'date': current['date'] if 'date' in df.columns else current['datetime'],
                    'pattern': 'upward_breakout',
                    'strength': (current['close'] - recent_high) / recent_high,
                    'volume_ratio': current['volume'] / df.iloc[i-5:i]['volume'].mean()
                })
            
            # 向下突破
            elif current['close'] < recent_low and current['volume'] > df.iloc[i-5:i]['volume'].mean() * 1.5:
                breakouts.append({
                    'date': current['date'] if 'date' in df.columns else current['datetime'],
                    'pattern': 'downward_breakout',
                    'strength': (recent_low - current['close']) / recent_low,
                    'volume_ratio': current['volume'] / df.iloc[i-5:i]['volume'].mean()
                })
        
        return breakouts