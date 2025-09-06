import { apiService } from './api';
import type {
  StockInfo,
  StockQueryResult,
  NaturalLanguageQuery,
  KlineData,
  SimilarPattern,
  PatternSearchRequest,
  IndicatorCategories,
  QueryStats,
  DateRange
} from '@/types';

// 股票相关API服务
export class StockService {
  
  // 自然语言查询股票
  static async naturalLanguageQuery(params: NaturalLanguageQuery): Promise<StockQueryResult[]> {
    return apiService.post('/api/query/natural-language', params);
  }

  // 获取股票K线数据
  static async getKlineData(
    stockCode: string,
    dateRange?: DateRange,
    limit?: number
  ): Promise<{ stock_code: string; data: KlineData[]; total_count: number }> {
    const params: any = {};
    if (dateRange?.start_date) params.start_date = dateRange.start_date;
    if (dateRange?.end_date) params.end_date = dateRange.end_date;
    if (limit) params.limit = limit;
    
    return apiService.get(`/api/stocks/${stockCode}/kline`, params);
  }

  // 查找相似形态
  static async findSimilarPatterns(params: PatternSearchRequest): Promise<SimilarPattern[]> {
    return apiService.post('/api/stocks/similar-patterns', params);
  }

  // 获取可用指标列表
  static async getIndicators(): Promise<{
    all_indicators: string[];
    categories: IndicatorCategories;
  }> {
    return apiService.get('/api/indicators');
  }

  // 搜索股票
  static async searchStocks(params: {
    query?: string;
    sector?: string;
    market?: string;
    limit?: number;
  }): Promise<{
    stocks: StockInfo[];
    total_count: number;
  }> {
    return apiService.get('/api/stocks/search', params);
  }

  // 获取查询统计
  static async getQueryStats(days: number = 7): Promise<{
    stats: {
      query_type: string;
      query_count: number;
      avg_execution_time: number;
      avg_result_count: number;
    }[];
    period_days: number;
  }> {
    return apiService.get('/api/stats/query', { days });
  }

  // 重新加载数据
  static async reloadData(stockCodes?: string[]): Promise<{
    processed_count: number;
    total_count: number;
    errors: string[];
  }> {
    return apiService.post('/api/data/reload', { stock_codes: stockCodes });
  }

  // 健康检查
  static async healthCheck(): Promise<{
    status: string;
    timestamp: string;
  }> {
    return apiService.get('/health');
  }
}