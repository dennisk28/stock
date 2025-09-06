from typing import Dict, List, Callable, Any, Optional
import pandas as pd
import numpy as np
from abc import ABC, abstractmethod
import talib
from functools import wraps

class BaseIndicator(ABC):
    """技术指标基类"""
    
    @abstractmethod
    def calculate(self, data: pd.DataFrame, **params) -> pd.Series:
        pass
    
    @property
    @abstractmethod
    def name(self) -> str:
        pass
    
    @property
    def default_params(self) -> Dict[str, Any]:
        return {}

def indicator_calculator(name: str, default_params: Dict[str, Any] = None):
    """指标计算器装饰器"""
    def decorator(func):
        @wraps(func)
        def wrapper(data: pd.DataFrame, **params):
            # 合并默认参数
            final_params = (default_params or {}).copy()
            final_params.update(params)
            return func(data, **final_params)
        
        wrapper.indicator_name = name
        wrapper.default_params = default_params or {}
        return wrapper
    return decorator

class IndicatorManager:
    """指标管理器"""
    
    def __init__(self):
        self.indicators: Dict[str, Callable] = {}
        self.custom_indicators: Dict[str, 'CustomIndicator'] = {}
        self._register_builtin_indicators()
    
    def _register_builtin_indicators(self):
        """注册内置指标"""
        # 趋势指标
        self.register_indicator('sma', calculate_sma)
        self.register_indicator('ema', calculate_ema)
        self.register_indicator('wma', calculate_wma)
        self.register_indicator('bollinger_bands', calculate_bollinger_bands)
        self.register_indicator('sar', calculate_sar)
        
        # 动量指标
        self.register_indicator('rsi', calculate_rsi)
        self.register_indicator('macd', calculate_macd)
        self.register_indicator('kdj', calculate_kdj)
        self.register_indicator('stoch', calculate_stoch)
        self.register_indicator('williams_r', calculate_williams_r)
        self.register_indicator('cci', calculate_cci)
        self.register_indicator('roc', calculate_roc)
        
        # 波动率指标
        self.register_indicator('atr', calculate_atr)
        self.register_indicator('volatility', calculate_volatility)
        self.register_indicator('bb_width', calculate_bb_width)
        
        # 成交量指标
        self.register_indicator('obv', calculate_obv)
        self.register_indicator('volume_sma', calculate_volume_sma)
        self.register_indicator('chaikin_mf', calculate_chaikin_mf)
        self.register_indicator('vwap', calculate_vwap)
        
        # 其他指标
        self.register_indicator('adx', calculate_adx)
        self.register_indicator('trix', calculate_trix)
        self.register_indicator('dmi', calculate_dmi)
    
    def register_indicator(self, name: str, calculator: Callable):
        """注册指标"""
        self.indicators[name] = calculator
    
    def calculate_indicator(self, name: str, data: pd.DataFrame, **params) -> Any:
        """计算指标"""
        if name not in self.indicators:
            raise ValueError(f"Unknown indicator: {name}")
        
        return self.indicators[name](data, **params)
    
    def get_available_indicators(self) -> List[str]:
        """获取可用指标列表"""
        return list(self.indicators.keys())
    
    def register_custom_indicator(self, custom_indicator: 'CustomIndicator'):
        """注册自定义指标"""
        self.custom_indicators[custom_indicator.name] = custom_indicator
    
    def calculate_custom_indicator(self, name: str, data: pd.DataFrame, 
                                 formula: str, params: Dict[str, Any]) -> pd.Series:
        """计算自定义指标"""
        custom_indicator = CustomIndicator(name, formula, params)
        return custom_indicator.calculate(data)

# 趋势指标实现
@indicator_calculator('sma', {'period': 20})
def calculate_sma(data: pd.DataFrame, period: int = 20, column: str = 'close') -> pd.Series:
    """简单移动平均"""
    return data[column].rolling(window=period).mean()

@indicator_calculator('ema', {'period': 20})
def calculate_ema(data: pd.DataFrame, period: int = 20, column: str = 'close') -> pd.Series:
    """指数移动平均"""
    return data[column].ewm(span=period, adjust=False).mean()

@indicator_calculator('wma', {'period': 20})
def calculate_wma(data: pd.DataFrame, period: int = 20, column: str = 'close') -> pd.Series:
    """加权移动平均"""
    weights = np.arange(1, period + 1)
    return data[column].rolling(period).apply(
        lambda x: np.dot(x, weights) / weights.sum(), raw=True
    )

@indicator_calculator('bollinger_bands', {'period': 20, 'std_dev': 2})
def calculate_bollinger_bands(data: pd.DataFrame, period: int = 20, 
                            std_dev: float = 2, column: str = 'close') -> Dict[str, pd.Series]:
    """布林带"""
    sma = data[column].rolling(window=period).mean()
    std = data[column].rolling(window=period).std()
    
    return {
        'upper': sma + (std * std_dev),
        'middle': sma,
        'lower': sma - (std * std_dev)
    }

@indicator_calculator('sar', {'af': 0.02, 'max_af': 0.2})
def calculate_sar(data: pd.DataFrame, af: float = 0.02, max_af: float = 0.2) -> pd.Series:
    """抛物线SAR"""
    try:
        return pd.Series(talib.SAR(data['high'].values, data['low'].values, 
                                  acceleration=af, maximum=max_af), index=data.index)
    except:
        # 如果talib不可用，使用简化实现
        return _calculate_sar_simple(data, af, max_af)

def _calculate_sar_simple(data: pd.DataFrame, af: float = 0.02, max_af: float = 0.2) -> pd.Series:
    """SAR简化实现"""
    sar = np.zeros(len(data))
    if len(data) < 2:
        return pd.Series(sar, index=data.index)
    
    # 简化的SAR计算
    sar[0] = data['low'].iloc[0]
    for i in range(1, len(data)):
        sar[i] = sar[i-1] + af * (data['high'].iloc[i-1] - sar[i-1])
    
    return pd.Series(sar, index=data.index)

# 动量指标实现
@indicator_calculator('rsi', {'period': 14})
def calculate_rsi(data: pd.DataFrame, period: int = 14, column: str = 'close') -> pd.Series:
    """相对强弱指数"""
    delta = data[column].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    return rsi

@indicator_calculator('macd', {'fast': 12, 'slow': 26, 'signal': 9})
def calculate_macd(data: pd.DataFrame, fast: int = 12, slow: int = 26, 
                  signal: int = 9, column: str = 'close') -> Dict[str, pd.Series]:
    """MACD指标"""
    ema_fast = data[column].ewm(span=fast).mean()
    ema_slow = data[column].ewm(span=slow).mean()
    macd_line = ema_fast - ema_slow
    signal_line = macd_line.ewm(span=signal).mean()
    histogram = macd_line - signal_line
    
    return {
        'macd': macd_line,
        'signal': signal_line,
        'histogram': histogram
    }

@indicator_calculator('kdj', {'k_period': 9, 'd_period': 3, 'j_factor': 3})
def calculate_kdj(data: pd.DataFrame, k_period: int = 9, d_period: int = 3, 
                 j_factor: int = 3) -> Dict[str, pd.Series]:
    """KDJ指标"""
    low_min = data['low'].rolling(window=k_period).min()
    high_max = data['high'].rolling(window=k_period).max()
    
    rsv = (data['close'] - low_min) / (high_max - low_min) * 100
    k = rsv.ewm(alpha=1/d_period).mean()
    d = k.ewm(alpha=1/d_period).mean()
    j = j_factor * k - (j_factor - 1) * d
    
    return {'k': k, 'd': d, 'j': j}

@indicator_calculator('stoch', {'k_period': 14, 'd_period': 3})
def calculate_stoch(data: pd.DataFrame, k_period: int = 14, 
                   d_period: int = 3) -> Dict[str, pd.Series]:
    """随机指标"""
    low_min = data['low'].rolling(window=k_period).min()
    high_max = data['high'].rolling(window=k_period).max()
    
    k_percent = (data['close'] - low_min) / (high_max - low_min) * 100
    d_percent = k_percent.rolling(window=d_period).mean()
    
    return {'k': k_percent, 'd': d_percent}

@indicator_calculator('williams_r', {'period': 14})
def calculate_williams_r(data: pd.DataFrame, period: int = 14) -> pd.Series:
    """威廉指标"""
    high_max = data['high'].rolling(window=period).max()
    low_min = data['low'].rolling(window=period).min()
    
    wr = (high_max - data['close']) / (high_max - low_min) * -100
    return wr

@indicator_calculator('cci', {'period': 14})
def calculate_cci(data: pd.DataFrame, period: int = 14) -> pd.Series:
    """顺势指标"""
    tp = (data['high'] + data['low'] + data['close']) / 3
    sma_tp = tp.rolling(window=period).mean()
    mad = tp.rolling(window=period).apply(lambda x: np.mean(np.abs(x - x.mean())))
    
    cci = (tp - sma_tp) / (0.015 * mad)
    return cci

@indicator_calculator('roc', {'period': 12})
def calculate_roc(data: pd.DataFrame, period: int = 12, column: str = 'close') -> pd.Series:
    """变动率指标"""
    return ((data[column] - data[column].shift(period)) / data[column].shift(period)) * 100

# 波动率指标实现
@indicator_calculator('atr', {'period': 14})
def calculate_atr(data: pd.DataFrame, period: int = 14) -> pd.Series:
    """平均真实波动范围"""
    high_low = data['high'] - data['low']
    high_close = np.abs(data['high'] - data['close'].shift())
    low_close = np.abs(data['low'] - data['close'].shift())
    
    tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
    atr = tr.rolling(window=period).mean()
    return atr

@indicator_calculator('volatility', {'period': 20})
def calculate_volatility(data: pd.DataFrame, period: int = 20, 
                        column: str = 'close', annualize: bool = False) -> pd.Series:
    """波动率"""
    returns = data[column].pct_change()
    volatility = returns.rolling(window=period).std()
    
    if annualize:
        volatility = volatility * np.sqrt(252)  # 年化
    
    return volatility

@indicator_calculator('bb_width', {'period': 20, 'std_dev': 2})
def calculate_bb_width(data: pd.DataFrame, period: int = 20, 
                      std_dev: float = 2, column: str = 'close') -> pd.Series:
    """布林带宽度"""
    bb = calculate_bollinger_bands(data, period, std_dev, column)
    width = (bb['upper'] - bb['lower']) / bb['middle']
    return width

# 成交量指标实现
@indicator_calculator('obv', {})
def calculate_obv(data: pd.DataFrame) -> pd.Series:
    """能量潮"""
    obv = np.zeros(len(data))
    obv[0] = data['volume'].iloc[0]
    
    for i in range(1, len(data)):
        if data['close'].iloc[i] > data['close'].iloc[i-1]:
            obv[i] = obv[i-1] + data['volume'].iloc[i]
        elif data['close'].iloc[i] < data['close'].iloc[i-1]:
            obv[i] = obv[i-1] - data['volume'].iloc[i]
        else:
            obv[i] = obv[i-1]
    
    return pd.Series(obv, index=data.index)

@indicator_calculator('volume_sma', {'period': 20})
def calculate_volume_sma(data: pd.DataFrame, period: int = 20) -> pd.Series:
    """成交量移动平均"""
    return data['volume'].rolling(window=period).mean()

@indicator_calculator('chaikin_mf', {'period': 20})
def calculate_chaikin_mf(data: pd.DataFrame, period: int = 20) -> pd.Series:
    """佳庆资金流量"""
    mf_multiplier = ((data['close'] - data['low']) - (data['high'] - data['close'])) / (data['high'] - data['low'])
    mf_volume = mf_multiplier * data['volume']
    cmf = mf_volume.rolling(window=period).sum() / data['volume'].rolling(window=period).sum()
    return cmf

@indicator_calculator('vwap', {})
def calculate_vwap(data: pd.DataFrame) -> pd.Series:
    """成交量加权平均价格"""
    typical_price = (data['high'] + data['low'] + data['close']) / 3
    vwap = (typical_price * data['volume']).cumsum() / data['volume'].cumsum()
    return vwap

# 其他指标实现
@indicator_calculator('adx', {'period': 14})
def calculate_adx(data: pd.DataFrame, period: int = 14) -> Dict[str, pd.Series]:
    """平均方向性指数"""
    high = data['high']
    low = data['low']
    close = data['close']
    
    # 计算方向性移动
    plus_dm = high.diff()
    minus_dm = low.diff() * -1
    
    plus_dm[plus_dm < 0] = 0
    minus_dm[minus_dm < 0] = 0
    
    # 计算真实波动范围
    tr = calculate_atr(data, 1)
    
    # 计算方向性指标
    plus_di = 100 * (plus_dm.rolling(period).mean() / tr.rolling(period).mean())
    minus_di = 100 * (minus_dm.rolling(period).mean() / tr.rolling(period).mean())
    
    # 计算ADX
    dx = 100 * np.abs(plus_di - minus_di) / (plus_di + minus_di)
    adx = dx.rolling(period).mean()
    
    return {'adx': adx, 'plus_di': plus_di, 'minus_di': minus_di}

@indicator_calculator('trix', {'period': 14})
def calculate_trix(data: pd.DataFrame, period: int = 14, column: str = 'close') -> pd.Series:
    """TRIX指标"""
    ema1 = data[column].ewm(span=period).mean()
    ema2 = ema1.ewm(span=period).mean()
    ema3 = ema2.ewm(span=period).mean()
    
    trix = ema3.pct_change() * 10000
    return trix

@indicator_calculator('dmi', {'period': 14})
def calculate_dmi(data: pd.DataFrame, period: int = 14) -> Dict[str, pd.Series]:
    """方向性移动指标"""
    return calculate_adx(data, period)  # DMI和ADX使用相同的计算

class CustomIndicator:
    """自定义指标"""
    
    def __init__(self, name: str, formula: str, parameters: Dict[str, Any]):
        self.name = name
        self.formula = formula
        self.parameters = parameters
    
    def calculate(self, data: pd.DataFrame) -> pd.Series:
        """计算自定义指标"""
        try:
            # 创建安全的执行环境
            safe_dict = {
                'data': data,
                'np': np,
                'pd': pd,
                **self.parameters
            }
            
            # 添加常用函数
            safe_dict.update({
                'sma': lambda series, period: series.rolling(period).mean(),
                'ema': lambda series, period: series.ewm(span=period).mean(),
                'std': lambda series, period: series.rolling(period).std(),
                'max': lambda series, period: series.rolling(period).max(),
                'min': lambda series, period: series.rolling(period).min(),
                'sum': lambda series, period: series.rolling(period).sum(),
            })
            
            # 执行公式
            result = eval(self.formula, {"__builtins__": {}}, safe_dict)
            
            if isinstance(result, pd.Series):
                return result
            else:
                return pd.Series(result, index=data.index)
                
        except Exception as e:
            raise ValueError(f"Error calculating custom indicator {self.name}: {str(e)}")

# 指标分类
TREND_INDICATORS = ['sma', 'ema', 'wma', 'bollinger_bands', 'sar']
MOMENTUM_INDICATORS = ['rsi', 'macd', 'kdj', 'stoch', 'williams_r', 'cci', 'roc']
VOLATILITY_INDICATORS = ['atr', 'volatility', 'bb_width']
VOLUME_INDICATORS = ['obv', 'volume_sma', 'chaikin_mf', 'vwap']
OTHER_INDICATORS = ['adx', 'trix', 'dmi']

ALL_INDICATORS = (TREND_INDICATORS + MOMENTUM_INDICATORS + 
                 VOLATILITY_INDICATORS + VOLUME_INDICATORS + OTHER_INDICATORS)