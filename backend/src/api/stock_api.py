from fastapi import APIRouter, HTTPException, Depends, Query
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import date, datetime
import pandas as pd
from ..data_processing import ClickHouseStorage
from ..models import StockResult
from .nl_query_parser import NLQueryParser
from ..config import get_settings
import time
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

# 请求模型
class NaturalLanguageQuery(BaseModel):
    query: str = Field(..., description="自然语言查询", example="最近5天波动率排名前10的股票")
    limit: Optional[int] = Field(100, description="返回结果数量限制")

class StockQueryRequest(BaseModel):
    stock_codes: Optional[List[str]] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    indicators: Optional[List[str]] = None

class PatternSearchRequest(BaseModel):
    base_stock_code: str = Field(..., description="基准股票代码")
    base_date: date = Field(..., description="基准日期")
    pattern_length: int = Field(20, description="形态长度（天数）")
    similarity_threshold: float = Field(0.8, description="相似度阈值")
    top_k: int = Field(10, description="返回前K个结果")

# 响应模型
class StockQueryResponse(BaseModel):
    stock_code: str
    stock_name: str
    date: date
    indicators: Dict[str, Any]

class QueryStatsResponse(BaseModel):
    total_results: int
    execution_time_ms: int
    query_conditions: str

class SimilarPatternResponse(BaseModel):
    stock_code: str
    start_date: date
    end_date: date
    similarity_score: float
    pattern_data: List[Dict[str, Any]]

# 依赖项
def get_storage():
    settings = get_settings()
    return ClickHouseStorage(
        host=settings.clickhouse_host,
        port=settings.clickhouse_port,
        database=settings.clickhouse_db,
        user=settings.clickhouse_user,
        password=settings.clickhouse_password
    )

def get_nl_parser():
    settings = get_settings()
    return NLQueryParser(
        openai_api_key=getattr(settings, 'openai_api_key', None)
    )

@router.post("/query/natural-language", response_model=List[StockQueryResponse])
async def natural_language_query(
    request: NaturalLanguageQuery,
    storage: ClickHouseStorage = Depends(get_storage),
    nl_parser: NLQueryParser = Depends(get_nl_parser)
):
    """
    自然语言股票查询
    
    支持的查询示例：
    - "最近5天波动率排名前10的股票"
    - "昨天突破20日均线的股票"
    - "RSI小于30且MACD金叉的股票"
    - "成交量放大3倍以上的股票"
    """
    try:
        start_time = time.time()
        
        # 解析自然语言查询
        conditions = await nl_parser.parse_query(request.query)
        
        # 生成SQL查询
        sql = nl_parser.generate_sql(conditions)
        logger.info(f"Generated SQL: {sql}")
        
        # 执行查询
        result_df = await storage.query_data(sql)
        
        # 转换结果
        results = []
        for _, row in result_df.iterrows():
            # 构建指标字典
            indicators = {}
            for col in row.index:
                if col not in ['stock_code', 'stock_name', 'date'] and pd.notna(row[col]):
                    indicators[col] = row[col]
            
            results.append(StockQueryResponse(
                stock_code=row['stock_code'],
                stock_name=row.get('stock_name', ''),
                date=row['date'],
                indicators=indicators
            ))
        
        # 应用限制
        if request.limit:
            results = results[:request.limit]
        
        # 记录查询日志
        execution_time = int((time.time() - start_time) * 1000)
        await storage.save_query_log(
            query_text=request.query,
            query_type='natural_language',
            parsed_conditions=str(conditions.__dict__),
            execution_time_ms=execution_time,
            result_count=len(results)
        )
        
        return results
        
    except Exception as e:
        logger.error(f"Natural language query failed: {e}")
        raise HTTPException(status_code=500, detail=f"查询失败: {str(e)}")

@router.get("/stocks/{stock_code}/kline")
async def get_kline_data(
    stock_code: str,
    start_date: Optional[date] = Query(None, description="开始日期"),
    end_date: Optional[date] = Query(None, description="结束日期"),
    limit: Optional[int] = Query(None, description="数据条数限制"),
    storage: ClickHouseStorage = Depends(get_storage)
):
    """获取指定股票的K线数据"""
    try:
        df = await storage.get_stock_data(stock_code, start_date, end_date, limit)
        
        if df.empty:
            raise HTTPException(status_code=404, detail=f"未找到股票 {stock_code} 的数据")
        
        # 转换为字典列表
        data = df.to_dict('records')
        
        # 处理日期格式
        for record in data:
            if 'date' in record and record['date']:
                record['date'] = record['date'].strftime('%Y-%m-%d')
        
        return {
            'stock_code': stock_code,
            'data': data,
            'total_count': len(data)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get kline data failed: {e}")
        raise HTTPException(status_code=500, detail=f"获取K线数据失败: {str(e)}")

@router.post("/stocks/similar-patterns", response_model=List[SimilarPatternResponse])
async def find_similar_patterns(
    request: PatternSearchRequest,
    storage: ClickHouseStorage = Depends(get_storage)
):
    """查找相似的K线形态"""
    try:
        from ..indicators import PatternMatcher
        
        # 获取基准股票数据
        base_data = await storage.get_stock_data(
            request.base_stock_code,
            start_date=request.base_date - timedelta(days=request.pattern_length + 10),
            end_date=request.base_date
        )
        
        if base_data.empty:
            raise HTTPException(status_code=404, detail=f"未找到基准股票数据")
        
        # 获取所有股票数据进行比较
        all_stocks_sql = """
        SELECT DISTINCT stock_code 
        FROM daily_kline 
        WHERE date >= %(start_date)s AND date <= %(end_date)s
        """
        stocks_df = await storage.query_data(all_stocks_sql, {
            'start_date': request.base_date - timedelta(days=30),
            'end_date': request.base_date
        })
        
        compare_data = {}
        for stock_code in stocks_df['stock_code'].tolist()[:50]:  # 限制比较数量
            if stock_code != request.base_stock_code:
                stock_data = await storage.get_stock_data(
                    stock_code,
                    start_date=request.base_date - timedelta(days=60),
                    end_date=request.base_date
                )
                if not stock_data.empty:
                    compare_data[stock_code] = stock_data
        
        # 执行形态匹配
        pattern_matcher = PatternMatcher()
        similar_patterns = pattern_matcher.find_similar_patterns(
            base_data,
            compare_data,
            pattern_length=request.pattern_length,
            similarity_threshold=request.similarity_threshold,
            top_k=request.top_k
        )
        
        # 转换结果格式
        results = []
        for pattern in similar_patterns:
            results.append(SimilarPatternResponse(
                stock_code=pattern['stock_code'],
                start_date=pattern['start_date'],
                end_date=pattern['end_date'],
                similarity_score=pattern['similarity_score'],
                pattern_data=pattern['pattern_data']
            ))
        
        return results
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Pattern matching failed: {e}")
        raise HTTPException(status_code=500, detail=f"形态匹配失败: {str(e)}")

@router.get("/indicators")
async def list_indicators():
    """获取可用的技术指标列表"""
    from ..indicators import ALL_INDICATORS, TREND_INDICATORS, MOMENTUM_INDICATORS, VOLATILITY_INDICATORS, VOLUME_INDICATORS
    
    return {
        'all_indicators': ALL_INDICATORS,
        'categories': {
            'trend': TREND_INDICATORS,
            'momentum': MOMENTUM_INDICATORS,
            'volatility': VOLATILITY_INDICATORS,
            'volume': VOLUME_INDICATORS
        }
    }

@router.get("/stocks/search")
async def search_stocks(
    query: Optional[str] = Query(None, description="股票名称或代码搜索"),
    sector: Optional[str] = Query(None, description="行业筛选"),
    market: Optional[str] = Query(None, description="市场筛选 (SH/SZ)"),
    limit: int = Query(50, description="返回数量限制"),
    storage: ClickHouseStorage = Depends(get_storage)
):
    """搜索股票基本信息"""
    try:
        sql = "SELECT * FROM stock_info WHERE is_active = 1"
        params = {}
        
        conditions = []
        if query:
            conditions.append("(stock_code LIKE %(query)s OR stock_name LIKE %(query)s)")
            params['query'] = f"%{query}%"
        
        if sector:
            conditions.append("sector = %(sector)s")
            params['sector'] = sector
        
        if market:
            conditions.append("market = %(market)s")
            params['market'] = market.upper()
        
        if conditions:
            sql += " AND " + " AND ".join(conditions)
        
        sql += f" ORDER BY stock_code LIMIT {limit}"
        
        result_df = await storage.query_data(sql, params)
        
        return {
            'stocks': result_df.to_dict('records'),
            'total_count': len(result_df)
        }
        
    except Exception as e:
        logger.error(f"Stock search failed: {e}")
        raise HTTPException(status_code=500, detail=f"股票搜索失败: {str(e)}")

@router.get("/stats/query")
async def get_query_stats(
    days: int = Query(7, description="统计天数"),
    storage: ClickHouseStorage = Depends(get_storage)
):
    """获取查询统计信息"""
    try:
        sql = """
        SELECT 
            query_type,
            count() as query_count,
            avg(execution_time_ms) as avg_execution_time,
            avg(result_count) as avg_result_count
        FROM query_logs 
        WHERE created_at >= now() - INTERVAL %(days)s DAY
        GROUP BY query_type
        ORDER BY query_count DESC
        """
        
        result_df = await storage.query_data(sql, {'days': days})
        
        return {
            'stats': result_df.to_dict('records'),
            'period_days': days
        }
        
    except Exception as e:
        logger.error(f"Query stats failed: {e}")
        raise HTTPException(status_code=500, detail=f"统计查询失败: {str(e)}")

@router.post("/data/reload")
async def reload_stock_data(
    stock_codes: Optional[List[str]] = None,
    storage: ClickHouseStorage = Depends(get_storage)
):
    """重新加载股票数据"""
    try:
        from ..data_processing import DataFetcher, DataProcessor
        from ..config import get_settings
        
        settings = get_settings()
        config = {
            'file_system': {
                'data_path': settings.data_path
            }
        }
        
        fetcher = DataFetcher(config)
        processor = DataProcessor()
        
        # 获取要处理的股票代码
        if not stock_codes:
            stock_list = await fetcher.get_stock_list('file_system')
            stock_codes = [stock['stock_code'] for stock in stock_list[:10]]  # 限制数量
        
        processed_count = 0
        errors = []
        
        for stock_code in stock_codes:
            try:
                # 获取数据
                stock_data = await fetcher.fetch_data(
                    'file_system', stock_code, 'daily'
                )
                
                # 处理数据
                processed_data = await processor.process_daily_data(stock_data)
                
                # 保存数据
                success = await storage.save_daily_data(processed_data, stock_code)
                if success:
                    processed_count += 1
                else:
                    errors.append(f"保存股票 {stock_code} 数据失败")
                    
            except Exception as e:
                errors.append(f"处理股票 {stock_code} 失败: {str(e)}")
        
        return {
            'processed_count': processed_count,
            'total_count': len(stock_codes),
            'errors': errors
        }
        
    except Exception as e:
        logger.error(f"Data reload failed: {e}")
        raise HTTPException(status_code=500, detail=f"数据重载失败: {str(e)}")