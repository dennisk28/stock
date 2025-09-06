from typing import List, Dict, Tuple, Optional
import pandas as pd
import numpy as np
from scipy.spatial.distance import euclidean, cosine
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics.pairwise import cosine_similarity
import logging

logger = logging.getLogger(__name__)

class PatternMatcher:
    """K线形态匹配器"""
    
    def __init__(self):
        self.scaler = MinMaxScaler()
    
    def find_similar_patterns(self, base_data: pd.DataFrame, 
                            compare_data: Dict[str, pd.DataFrame],
                            pattern_length: int = 20,
                            similarity_threshold: float = 0.8,
                            top_k: int = 10) -> List[Dict]:
        """查找相似的K线形态"""
        if len(base_data) < pattern_length:
            raise ValueError(f"Base data length {len(base_data)} is less than pattern_length {pattern_length}")
        
        # 提取基准形态特征
        base_pattern = self._extract_pattern_features(base_data.tail(pattern_length))
        
        similar_patterns = []
        
        for stock_code, stock_data in compare_data.items():
            if len(stock_data) < pattern_length:
                continue
            
            try:
                # 滑动窗口匹配
                for i in range(pattern_length, len(stock_data) + 1):
                    window_data = stock_data.iloc[i-pattern_length:i]
                    window_pattern = self._extract_pattern_features(window_data)
                    
                    # 计算相似度
                    similarity = self._calculate_similarity(base_pattern, window_pattern)
                    
                    if similarity >= similarity_threshold:
                        similar_patterns.append({
                            'stock_code': stock_code,
                            'start_date': window_data.index[0],
                            'end_date': window_data.index[-1],
                            'similarity_score': similarity,
                            'pattern_data': window_data.to_dict('records')
                        })
            
            except Exception as e:
                logger.warning(f"Error matching patterns for stock {stock_code}: {e}")
                continue
        
        # 按相似度排序并返回前K个
        similar_patterns.sort(key=lambda x: x['similarity_score'], reverse=True)
        return similar_patterns[:top_k]
    
    def _extract_pattern_features(self, data: pd.DataFrame) -> np.ndarray:
        """提取K线形态特征"""
        features = []
        
        # 1. 价格特征 (标准化后的OHLC)
        price_features = self._normalize_prices(data[['open', 'high', 'low', 'close']])
        features.extend(price_features.flatten())
        
        # 2. 价格变化率特征
        returns = data['close'].pct_change().fillna(0)
        features.extend(returns.values)
        
        # 3. 成交量特征 (标准化)
        volume_normalized = self._normalize_volume(data['volume'])
        features.extend(volume_normalized)
        
        # 4. 技术指标特征
        tech_features = self._extract_technical_features(data)
        features.extend(tech_features)
        
        # 5. 形态几何特征
        geometric_features = self._extract_geometric_features(data)
        features.extend(geometric_features)
        
        return np.array(features)
    
    def _normalize_prices(self, price_data: pd.DataFrame) -> pd.DataFrame:
        """标准化价格数据"""
        # 使用第一个收盘价作为基准进行标准化
        base_price = price_data['close'].iloc[0]
        normalized = price_data / base_price
        return normalized
    
    def _normalize_volume(self, volume_data: pd.Series) -> List[float]:
        """标准化成交量数据"""
        if volume_data.max() == 0:
            return [0] * len(volume_data)
        
        # 使用最大值标准化
        normalized = volume_data / volume_data.max()
        return normalized.tolist()
    
    def _extract_technical_features(self, data: pd.DataFrame) -> List[float]:
        """提取技术指标特征"""
        features = []
        
        # RSI
        if 'rsi' in data.columns and not data['rsi'].isna().all():
            features.append(data['rsi'].iloc[-1] / 100.0)  # 标准化到0-1
        else:
            features.append(0.5)  # 默认值
        
        # MACD信号
        if 'macd' in data.columns and 'macd_signal' in data.columns:
            macd_diff = data['macd'].iloc[-1] - data['macd_signal'].iloc[-1]
            features.append(np.tanh(macd_diff))  # 使用tanh标准化
        else:
            features.append(0.0)
        
        # 布林带位置
        if all(col in data.columns for col in ['bb_upper', 'bb_lower', 'close']):
            bb_position = ((data['close'].iloc[-1] - data['bb_lower'].iloc[-1]) / 
                          (data['bb_upper'].iloc[-1] - data['bb_lower'].iloc[-1]))
            features.append(np.clip(bb_position, 0, 1))
        else:
            features.append(0.5)
        
        # 移动平均趋势
        if all(col in data.columns for col in ['ma5', 'ma20']):
            ma_trend = (data['ma5'].iloc[-1] - data['ma20'].iloc[-1]) / data['ma20'].iloc[-1]
            features.append(np.tanh(ma_trend * 10))  # 放大并标准化
        else:
            features.append(0.0)
        
        return features
    
    def _extract_geometric_features(self, data: pd.DataFrame) -> List[float]:
        """提取几何形态特征"""
        features = []
        
        # 1. 整体趋势 (线性回归斜率)
        x = np.arange(len(data))
        y = data['close'].values
        slope = np.polyfit(x, y, 1)[0] / data['close'].mean()  # 标准化斜率
        features.append(np.tanh(slope * 100))
        
        # 2. 波动性 (标准差相对于均值)
        volatility = data['close'].std() / data['close'].mean()
        features.append(np.tanh(volatility * 10))
        
        # 3. 上影线和下影线特征
        upper_shadows = data['high'] - data[['open', 'close']].max(axis=1)
        lower_shadows = data[['open', 'close']].min(axis=1) - data['low']
        total_range = data['high'] - data['low']
        
        avg_upper_shadow_ratio = (upper_shadows / total_range).mean()
        avg_lower_shadow_ratio = (lower_shadows / total_range).mean()
        
        features.extend([avg_upper_shadow_ratio, avg_lower_shadow_ratio])
        
        # 4. 实体大小特征
        body_sizes = np.abs(data['close'] - data['open'])
        avg_body_ratio = (body_sizes / total_range).mean()
        features.append(avg_body_ratio)
        
        # 5. 连续性特征 (gap的数量)
        gaps = np.abs(data['open'].shift(-1) - data['close']).fillna(0)
        gap_ratio = (gaps > 0.01 * data['close']).sum() / len(data)
        features.append(gap_ratio)
        
        return features
    
    def _calculate_similarity(self, pattern1: np.ndarray, pattern2: np.ndarray) -> float:
        """计算两个形态的相似度"""
        if len(pattern1) != len(pattern2):
            min_len = min(len(pattern1), len(pattern2))
            pattern1 = pattern1[:min_len]
            pattern2 = pattern2[:min_len]
        
        # 使用多种相似度度量的加权组合
        
        # 1. 余弦相似度 (权重: 0.4)
        cosine_sim = cosine_similarity([pattern1], [pattern2])[0][0]
        
        # 2. 欧几里得距离相似度 (权重: 0.3)
        euclidean_dist = euclidean(pattern1, pattern2)
        max_dist = np.sqrt(len(pattern1))  # 最大可能距离
        euclidean_sim = 1 - (euclidean_dist / max_dist)
        
        # 3. 皮尔逊相关系数 (权重: 0.3)
        correlation = np.corrcoef(pattern1, pattern2)[0, 1]
        if np.isnan(correlation):
            correlation = 0
        correlation_sim = (correlation + 1) / 2  # 转换到0-1范围
        
        # 加权组合
        weighted_similarity = (0.4 * cosine_sim + 
                             0.3 * euclidean_sim + 
                             0.3 * correlation_sim)
        
        return float(np.clip(weighted_similarity, 0, 1))
    
    def find_pattern_breakouts(self, data: pd.DataFrame, 
                             pattern_window: int = 20,
                             breakout_threshold: float = 0.02) -> List[Dict]:
        """查找突破形态"""
        breakouts = []
        
        if len(data) < pattern_window + 5:
            return breakouts
        
        for i in range(pattern_window, len(data) - 1):
            # 获取形态窗口
            pattern_data = data.iloc[i-pattern_window:i]
            current_point = data.iloc[i]
            next_point = data.iloc[i+1]
            
            # 计算支撑阻力位
            resistance = pattern_data['high'].max()
            support = pattern_data['low'].min()
            
            # 检测向上突破
            if (current_point['close'] <= resistance and 
                next_point['close'] > resistance * (1 + breakout_threshold)):
                
                breakouts.append({
                    'date': next_point.name,
                    'type': 'upward_breakout',
                    'breakout_price': next_point['close'],
                    'resistance_level': resistance,
                    'strength': (next_point['close'] - resistance) / resistance,
                    'volume_ratio': next_point['volume'] / pattern_data['volume'].mean()
                })
            
            # 检测向下突破
            elif (current_point['close'] >= support and 
                  next_point['close'] < support * (1 - breakout_threshold)):
                
                breakouts.append({
                    'date': next_point.name,
                    'type': 'downward_breakout',
                    'breakout_price': next_point['close'],
                    'support_level': support,
                    'strength': (support - next_point['close']) / support,
                    'volume_ratio': next_point['volume'] / pattern_data['volume'].mean()
                })
        
        return breakouts
    
    def detect_classic_patterns(self, data: pd.DataFrame) -> List[Dict]:
        """检测经典K线形态"""
        patterns = []
        
        if len(data) < 10:
            return patterns
        
        # 检测双顶/双底
        patterns.extend(self._detect_double_top_bottom(data))
        
        # 检测头肩顶/头肩底
        patterns.extend(self._detect_head_shoulders(data))
        
        # 检测三角形整理
        patterns.extend(self._detect_triangle_patterns(data))
        
        # 检测楔形形态
        patterns.extend(self._detect_wedge_patterns(data))
        
        return patterns
    
    def _detect_double_top_bottom(self, data: pd.DataFrame) -> List[Dict]:
        """检测双顶/双底形态"""
        patterns = []
        min_distance = 10  # 两个顶/底之间的最小距离
        
        # 寻找局部最高点和最低点
        highs = self._find_local_extrema(data['high'], 'max', window=5)
        lows = self._find_local_extrema(data['low'], 'min', window=5)
        
        # 检测双顶
        for i in range(len(highs) - 1):
            for j in range(i + 1, len(highs)):
                idx1, high1 = highs[i]
                idx2, high2 = highs[j]
                
                if idx2 - idx1 < min_distance:
                    continue
                
                # 检查两个高点是否相近
                if abs(high1 - high2) / max(high1, high2) < 0.03:  # 3%容忍度
                    patterns.append({
                        'type': 'double_top',
                        'start_date': data.index[idx1],
                        'end_date': data.index[idx2],
                        'peak1': high1,
                        'peak2': high2,
                        'strength': 1 - abs(high1 - high2) / max(high1, high2)
                    })
        
        # 检测双底
        for i in range(len(lows) - 1):
            for j in range(i + 1, len(lows)):
                idx1, low1 = lows[i]
                idx2, low2 = lows[j]
                
                if idx2 - idx1 < min_distance:
                    continue
                
                # 检查两个低点是否相近
                if abs(low1 - low2) / max(low1, low2) < 0.03:  # 3%容忍度
                    patterns.append({
                        'type': 'double_bottom',
                        'start_date': data.index[idx1],
                        'end_date': data.index[idx2],
                        'trough1': low1,
                        'trough2': low2,
                        'strength': 1 - abs(low1 - low2) / max(low1, low2)
                    })
        
        return patterns
    
    def _find_local_extrema(self, series: pd.Series, type: str, window: int = 5) -> List[Tuple[int, float]]:
        """寻找局部极值"""
        extrema = []
        
        for i in range(window, len(series) - window):
            if type == 'max':
                if all(series.iloc[i] >= series.iloc[j] for j in range(i-window, i+window+1) if j != i):
                    extrema.append((i, series.iloc[i]))
            else:  # min
                if all(series.iloc[i] <= series.iloc[j] for j in range(i-window, i+window+1) if j != i):
                    extrema.append((i, series.iloc[i]))
        
        return extrema
    
    def _detect_head_shoulders(self, data: pd.DataFrame) -> List[Dict]:
        """检测头肩形态 (简化版)"""
        patterns = []
        # 这里可以实现更复杂的头肩形态检测算法
        # 为了简化，暂时返回空列表
        return patterns
    
    def _detect_triangle_patterns(self, data: pd.DataFrame) -> List[Dict]:
        """检测三角形形态 (简化版)"""
        patterns = []
        # 这里可以实现三角形形态检测算法
        # 需要分析趋势线的收敛情况
        return patterns
    
    def _detect_wedge_patterns(self, data: pd.DataFrame) -> List[Dict]:
        """检测楔形形态 (简化版)"""
        patterns = []
        # 这里可以实现楔形形态检测算法
        return patterns