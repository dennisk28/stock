from typing import Dict, List, Optional, Any
import re
from datetime import datetime, date, timedelta
from ..models import QueryConditions, QueryCondition
import openai
import json
import logging

logger = logging.getLogger(__name__)

class NLQueryParser:
    """自然语言查询解析器"""
    
    def __init__(self, openai_api_key: Optional[str] = None, model: str = "gpt-3.5-turbo"):
        self.openai_api_key = openai_api_key
        self.model = model
        if openai_api_key:
            openai.api_key = openai_api_key
        
        # 预定义的关键词映射
        self.indicator_mapping = {
            # 中文指标名到英文名的映射
            "移动平均": "ma", "均线": "ma", "MA": "ma",
            "相对强弱指数": "rsi", "RSI": "rsi",
            "MACD": "macd", "macd": "macd",
            "成交量": "volume", "量": "volume",
            "波动率": "volatility", "波动性": "volatility",
            "KDJ": "kdj", "kdj": "kdj",
            "布林带": "bollinger_bands", "布林线": "bollinger_bands",
            "ATR": "atr", "真实波动": "atr",
            "收盘价": "close", "价格": "close",
            "开盘价": "open",
            "最高价": "high",
            "最低价": "low",
        }
        
        self.time_mapping = {
            "今天": 0, "昨天": 1, "前天": 2,
            "最近3天": 3, "最近5天": 5, "最近10天": 10,
            "最近一周": 7, "最近两周": 14, "最近一月": 30,
            "本周": 7, "本月": 30, "本年": 365
        }
        
        self.operator_mapping = {
            "大于": ">", "高于": ">", "超过": ">", "以上": ">",
            "小于": "<", "低于": "<", "少于": "<", "以下": "<",
            "等于": "=", "是": "=",
            "突破": ">", "跌破": "<",
            "排名前": "top", "前": "top", "排名后": "bottom", "后": "bottom"
        }
    
    async def parse_query(self, query: str) -> QueryConditions:
        """解析自然语言查询"""
        try:
            # 首先尝试基于规则的解析
            conditions = self._rule_based_parse(query)
            
            # 如果配置了OpenAI，使用AI增强解析
            if self.openai_api_key and not self._is_parse_complete(conditions):
                ai_conditions = await self._ai_parse(query)
                conditions = self._merge_conditions(conditions, ai_conditions)
            
            return conditions
            
        except Exception as e:
            logger.error(f"Error parsing query '{query}': {e}")
            # 返回默认条件
            return QueryConditions()
    
    def _rule_based_parse(self, query: str) -> QueryConditions:
        """基于规则的查询解析"""
        conditions = QueryConditions()
        query_lower = query.lower()
        
        # 解析时间范围
        time_range = self._extract_time_range(query)
        if time_range:
            conditions.time_range = time_range
        
        # 解析指标条件
        indicators_and_conditions = self._extract_indicators_and_conditions(query)
        conditions.filters.extend(indicators_and_conditions)
        
        # 解析排序和限制
        sort_info = self._extract_sort_and_limit(query)
        if sort_info:
            conditions.sort_by = sort_info.get('sort_by')
            conditions.sort_order = sort_info.get('order', 'desc')
            conditions.limit = sort_info.get('limit')
        
        # 解析逻辑操作符
        if '并且' in query or '且' in query or 'and' in query_lower:
            conditions.logic_operator = 'AND'
        elif '或者' in query or '或' in query or 'or' in query_lower:
            conditions.logic_operator = 'OR'
        
        return conditions
    
    def _extract_time_range(self, query: str) -> Optional[tuple]:
        """提取时间范围"""
        today = date.today()
        
        # 检查时间关键词
        for time_text, days in self.time_mapping.items():
            if time_text in query:
                start_date = today - timedelta(days=days)
                return (start_date, today)
        
        # 检查具体日期模式
        date_patterns = [
            r'(\d{4})[年\-/](\d{1,2})[月\-/](\d{1,2})[日]?',
            r'(\d{1,2})[月\-/](\d{1,2})[日]?',
            r'最近(\d+)天',
            r'过去(\d+)天'
        ]
        
        for pattern in date_patterns:
            match = re.search(pattern, query)
            if match:
                if '最近' in pattern or '过去' in pattern:
                    days = int(match.group(1))
                    start_date = today - timedelta(days=days)
                    return (start_date, today)
                # 其他日期模式的处理...
        
        return None
    
    def _extract_indicators_and_conditions(self, query: str) -> List[QueryCondition]:
        """提取指标和条件"""
        conditions = []
        
        # 数字模式
        number_pattern = r'(\d+(?:\.\d+)?)'
        
        # 检查各种指标条件
        for indicator_text, indicator_name in self.indicator_mapping.items():
            if indicator_text in query:
                # 寻找相关的操作符和数值
                indicator_pos = query.find(indicator_text)
                context = query[max(0, indicator_pos-10):indicator_pos+20]
                
                # 检查操作符
                operator = None
                for op_text, op_symbol in self.operator_mapping.items():
                    if op_text in context or op_text in query:
                        operator = op_symbol
                        break
                
                # 检查数值
                numbers = re.findall(number_pattern, context)
                if numbers:
                    value = float(numbers[0])
                    
                    if operator:
                        conditions.append(QueryCondition(
                            indicator=indicator_name,
                            operator=operator,
                            value=value
                        ))
        
        # 特殊模式处理
        self._handle_special_patterns(query, conditions)
        
        return conditions
    
    def _handle_special_patterns(self, query: str, conditions: List[QueryCondition]):
        """处理特殊查询模式"""
        
        # 处理"突破XX日均线"模式
        ma_breakthrough_pattern = r'突破(\d+)日均线'
        match = re.search(ma_breakthrough_pattern, query)
        if match:
            days = int(match.group(1))
            conditions.append(QueryCondition(
                indicator=f"ma{days}",
                operator=">",
                value="close"  # 特殊值，表示收盘价大于均线
            ))
        
        # 处理"成交量放大X倍"模式
        volume_amplify_pattern = r'成交量放大(\d+(?:\.\d+)?)倍'
        match = re.search(volume_amplify_pattern, query)
        if match:
            ratio = float(match.group(1))
            conditions.append(QueryCondition(
                indicator="volume",
                operator=">",
                value=f"volume_ma20*{ratio}"  # 特殊值
            ))
        
        # 处理"波动率排名前X"模式
        volatility_rank_pattern = r'波动率排名前(\d+)'
        match = re.search(volatility_rank_pattern, query)
        if match:
            limit = int(match.group(1))
            conditions.append(QueryCondition(
                indicator="volatility",
                operator="top",
                value=limit
            ))
        
        # 处理"RSI小于30"等具体数值模式
        rsi_pattern = r'RSI\s*([<>≤≥])\s*(\d+)'
        match = re.search(rsi_pattern, query)
        if match:
            operator = match.group(1)
            value = float(match.group(2))
            operator_map = {'<': '<', '>': '>', '≤': '<=', '≥': '>='}
            conditions.append(QueryCondition(
                indicator="rsi",
                operator=operator_map.get(operator, operator),
                value=value
            ))
    
    def _extract_sort_and_limit(self, query: str) -> Optional[Dict[str, Any]]:
        """提取排序和数量限制"""
        sort_info = {}
        
        # 提取数量限制
        limit_patterns = [
            r'前(\d+)(?:个|只|支)?',
            r'排名前(\d+)',
            r'top\s*(\d+)',
            r'最多(\d+)(?:个|只|支)?'
        ]
        
        for pattern in limit_patterns:
            match = re.search(pattern, query, re.IGNORECASE)
            if match:
                sort_info['limit'] = int(match.group(1))
                sort_info['order'] = 'desc'
                break
        
        # 提取排序字段
        if '波动率' in query:
            sort_info['sort_by'] = 'volatility'
        elif '成交量' in query:
            sort_info['sort_by'] = 'volume'
        elif 'RSI' in query:
            sort_info['sort_by'] = 'rsi'
        elif '涨幅' in query:
            sort_info['sort_by'] = 'daily_return'
        
        return sort_info if sort_info else None
    
    async def _ai_parse(self, query: str) -> QueryConditions:
        """使用AI进行查询解析"""
        prompt = f"""
        请解析以下自然语言股票查询，并返回结构化的查询条件。
        
        查询: {query}
        
        请按以下JSON格式返回：
        {{
            "indicators": ["指标名列表"],
            "filters": [
                {{
                    "indicator": "指标名",
                    "operator": "操作符",  // >, <, =, >=, <=, between, top, bottom
                    "value": "值"
                }}
            ],
            "time_range": {{"start": "开始日期", "end": "结束日期"}},
            "sort_by": "排序字段",
            "sort_order": "排序方向",  // asc 或 desc
            "limit": "数量限制",
            "logic_operator": "逻辑操作符"  // AND 或 OR
        }}
        
        支持的指标包括: ma5, ma10, ma20, rsi, macd, volume, volatility, close, open, high, low等
        """
        
        try:
            response = await openai.ChatCompletion.acreate(
                model=self.model,
                messages=[
                    {"role": "system", "content": "你是一个专业的股票查询解析器，擅长将自然语言转换为结构化查询条件。"},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.1
            )
            
            content = response.choices[0].message.content
            parsed_data = json.loads(content)
            
            # 转换为QueryConditions对象
            conditions = QueryConditions()
            conditions.indicators = parsed_data.get('indicators', [])
            conditions.sort_by = parsed_data.get('sort_by')
            conditions.sort_order = parsed_data.get('sort_order', 'desc')
            conditions.limit = parsed_data.get('limit')
            conditions.logic_operator = parsed_data.get('logic_operator', 'AND')
            
            # 转换时间范围
            time_range = parsed_data.get('time_range')
            if time_range:
                start_date = datetime.strptime(time_range['start'], '%Y-%m-%d').date()
                end_date = datetime.strptime(time_range['end'], '%Y-%m-%d').date()
                conditions.time_range = (start_date, end_date)
            
            # 转换过滤条件
            for filter_data in parsed_data.get('filters', []):
                condition = QueryCondition(
                    indicator=filter_data['indicator'],
                    operator=filter_data['operator'],
                    value=filter_data['value']
                )
                conditions.filters.append(condition)
            
            return conditions
            
        except Exception as e:
            logger.error(f"AI parsing failed: {e}")
            return QueryConditions()
    
    def _is_parse_complete(self, conditions: QueryConditions) -> bool:
        """检查解析是否完整"""
        return (len(conditions.filters) > 0 or 
                conditions.sort_by or 
                conditions.time_range)
    
    def _merge_conditions(self, rule_conditions: QueryConditions, 
                         ai_conditions: QueryConditions) -> QueryConditions:
        """合并规则解析和AI解析的结果"""
        # 以规则解析为主，AI解析补充
        merged = rule_conditions
        
        if not merged.time_range and ai_conditions.time_range:
            merged.time_range = ai_conditions.time_range
        
        if not merged.sort_by and ai_conditions.sort_by:
            merged.sort_by = ai_conditions.sort_by
            merged.sort_order = ai_conditions.sort_order
        
        if not merged.limit and ai_conditions.limit:
            merged.limit = ai_conditions.limit
        
        # 合并过滤条件（去重）
        existing_indicators = {f.indicator for f in merged.filters}
        for filter_cond in ai_conditions.filters:
            if filter_cond.indicator not in existing_indicators:
                merged.filters.append(filter_cond)
        
        return merged
    
    def generate_sql(self, conditions: QueryConditions) -> str:
        """将查询条件转换为SQL"""
        base_sql = """
        SELECT 
            dk.stock_code,
            si.stock_name,
            dk.date,
            dk.close,
            dk.volume,
            dk.ma5, dk.ma10, dk.ma20,
            dk.rsi, dk.macd, dk.volatility,
            dk.atr, dk.obv
        FROM daily_kline dk
        LEFT JOIN stock_info si ON dk.stock_code = si.stock_code
        WHERE 1=1
        """
        
        where_clauses = []
        
        # 添加时间范围条件
        if conditions.time_range:
            start_date, end_date = conditions.time_range
            where_clauses.append(f"dk.date >= '{start_date}' AND dk.date <= '{end_date}'")
        
        # 添加过滤条件
        for filter_cond in conditions.filters:
            clause = self._build_filter_clause(filter_cond)
            if clause:
                where_clauses.append(clause)
        
        # 构建完整SQL
        if where_clauses:
            logic_op = f" {conditions.logic_operator} "
            base_sql += " AND (" + logic_op.join(where_clauses) + ")"
        
        # 添加排序
        if conditions.sort_by:
            order_clause = f"ORDER BY dk.{conditions.sort_by} {conditions.sort_order}"
            base_sql += f" {order_clause}"
        
        # 添加限制
        if conditions.limit:
            base_sql += f" LIMIT {conditions.limit}"
        
        return base_sql
    
    def _build_filter_clause(self, filter_cond: QueryCondition) -> str:
        """构建过滤子句"""
        indicator = filter_cond.indicator
        operator = filter_cond.operator
        value = filter_cond.value
        
        # 处理特殊操作符
        if operator == "top":
            # 需要子查询来实现排名
            return f"dk.{indicator} IN (SELECT {indicator} FROM daily_kline ORDER BY {indicator} DESC LIMIT {value})"
        elif operator == "bottom":
            return f"dk.{indicator} IN (SELECT {indicator} FROM daily_kline ORDER BY {indicator} ASC LIMIT {value})"
        
        # 处理特殊值（如收盘价大于均线）
        if isinstance(value, str):
            if value == "close":
                return f"dk.close > dk.{indicator}"
            elif "*" in value:  # 如 volume_ma20*2
                return f"dk.{indicator} > {value.replace('*', ' * dk.')}"
        
        # 普通数值比较
        if operator == "between" and isinstance(value, (list, tuple)) and len(value) == 2:
            return f"dk.{indicator} BETWEEN {value[0]} AND {value[1]}"
        else:
            return f"dk.{indicator} {operator} {value}"