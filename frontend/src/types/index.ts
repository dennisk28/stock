// 股票基本信息
export interface StockInfo {
  stock_code: string;
  stock_name: string;
  market: 'SH' | 'SZ';
  sector?: string;
  industry?: string;
  list_date?: string;
}

// K线数据
export interface KlineData {
  date: string;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
  amount?: number;
}

// 技术指标数据
export interface IndicatorData {
  [key: string]: number | null;
}

// 股票查询结果
export interface StockQueryResult {
  stock_code: string;
  stock_name: string;
  date: string;
  indicators: IndicatorData;
}

// 自然语言查询请求
export interface NaturalLanguageQuery {
  query: string;
  limit?: number;
}

// 查询统计
export interface QueryStats {
  total_results: number;
  execution_time_ms: number;
  query_conditions: string;
}

// 相似形态
export interface SimilarPattern {
  stock_code: string;
  start_date: string;
  end_date: string;
  similarity_score: number;
  pattern_data: KlineData[];
}

// 形态搜索请求
export interface PatternSearchRequest {
  base_stock_code: string;
  base_date: string;
  pattern_length: number;
  similarity_threshold: number;
  top_k: number;
}

// 指标分类
export interface IndicatorCategories {
  trend: string[];
  momentum: string[];
  volatility: string[];
  volume: string[];
}

// API响应基础类型
export interface ApiResponse<T> {
  data: T;
  message?: string;
  success?: boolean;
}

// 分页参数
export interface PaginationParams {
  page?: number;
  page_size?: number;
}

// 日期范围
export interface DateRange {
  start_date?: string;
  end_date?: string;
}

// 筛选器
export interface StockFilter {
  market?: 'SH' | 'SZ';
  sector?: string;
  industry?: string;
  min_price?: number;
  max_price?: number;
  min_volume?: number;
  max_volume?: number;
}

// 用户偏好设置
export interface UserPreferences {
  default_indicators: string[];
  chart_theme: 'light' | 'dark';
  auto_refresh: boolean;
  refresh_interval: number;
}

// 查询历史
export interface QueryHistory {
  id: string;
  query: string;
  timestamp: string;
  result_count: number;
  execution_time: number;
}