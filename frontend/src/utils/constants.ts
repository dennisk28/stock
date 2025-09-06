// 常量定义

// 技术指标配置
export const INDICATOR_CONFIG = {
  // 趋势指标
  ma5: { name: 'MA5', color: '#ff6b6b', description: '5日移动平均线' },
  ma10: { name: 'MA10', color: '#4ecdc4', description: '10日移动平均线' },
  ma20: { name: 'MA20', color: '#45b7d1', description: '20日移动平均线' },
  ma60: { name: 'MA60', color: '#96ceb4', description: '60日移动平均线' },
  
  // 动量指标
  rsi: { name: 'RSI', color: '#f9ca24', description: '相对强弱指数' },
  macd: { name: 'MACD', color: '#6c5ce7', description: 'MACD指标' },
  kdj: { name: 'KDJ', color: '#fd79a8', description: 'KDJ指标' },
  
  // 成交量指标
  volume: { name: '成交量', color: '#fdcb6e', description: '成交量' },
  obv: { name: 'OBV', color: '#e17055', description: '能量潮指标' },
  
  // 波动率指标
  atr: { name: 'ATR', color: '#00b894', description: '平均真实波动范围' },
  volatility: { name: '波动率', color: '#0984e3', description: '价格波动率' },
};

// 时间范围选项
export const TIME_RANGE_OPTIONS = [
  { label: '1个月', value: '1M' },
  { label: '3个月', value: '3M' },
  { label: '6个月', value: '6M' },
  { label: '1年', value: '1Y' },
  { label: '全部', value: 'ALL' },
];

// 查询示例
export const QUERY_EXAMPLES = [
  '最近5天波动率排名前10的股票',
  '昨天突破20日均线的股票',
  'RSI小于30且MACD金叉的股票',
  '成交量放大3倍以上的股票',
  '布林带下轨附近的股票',
  '最近一周涨幅超过10%的股票',
];

// 行业分类
export const SECTOR_OPTIONS = [
  '银行',
  '房地产',
  '食品饮料',
  '电子',
  '医药生物',
  '化工',
  '机械设备',
  '电力设备',
  '汽车',
  '计算机',
  '通信',
  '传媒',
  '军工',
  '煤炭',
  '钢铁',
  '有色金属',
  '建筑材料',
  '建筑装饰',
  '轻工制造',
  '纺织服装',
];

// 市场选项
export const MARKET_OPTIONS = [
  { label: '上海交易所', value: 'SH' },
  { label: '深圳交易所', value: 'SZ' },
];

// 图表主题色彩
export const CHART_COLORS = {
  up: '#f5222d',    // 上涨红色
  down: '#52c41a',  // 下跌绿色
  neutral: '#666',  // 中性灰色
  volume: '#1890ff', // 成交量蓝色
  ma5: '#ff6b6b',   // MA5红色
  ma20: '#4ecdc4',  // MA20青色
  rsi: '#f9ca24',   // RSI黄色
  macd: '#6c5ce7',  // MACD紫色
};

// 分页配置
export const PAGE_SIZE_OPTIONS = [10, 20, 50, 100];
export const DEFAULT_PAGE_SIZE = 20;

// API超时时间
export const API_TIMEOUT = 30000;

// 本地存储键名
export const STORAGE_KEYS = {
  USER_PREFERENCES: 'user_preferences',
  QUERY_HISTORY: 'query_history',
  SELECTED_INDICATORS: 'selected_indicators',
  CHART_SETTINGS: 'chart_settings',
};

// 错误消息
export const ERROR_MESSAGES = {
  NETWORK_ERROR: '网络连接错误，请检查网络设置',
  TIMEOUT_ERROR: '请求超时，请稍后重试',
  PARSE_ERROR: '数据解析错误',
  UNKNOWN_ERROR: '未知错误，请稍后重试',
  INVALID_STOCK_CODE: '无效的股票代码格式',
  NO_DATA: '暂无数据',
};

// 成功消息
export const SUCCESS_MESSAGES = {
  QUERY_SUCCESS: '查询成功',
  DATA_LOADED: '数据加载完成',
  SETTINGS_SAVED: '设置保存成功',
};

// 正则表达式
export const REGEX = {
  STOCK_CODE: /^\d{6}$/,
  EMAIL: /^[^\s@]+@[^\s@]+\.[^\s@]+$/,
  PHONE: /^1[3-9]\d{9}$/,
};

// 默认配置
export const DEFAULT_CONFIG = {
  REFRESH_INTERVAL: 30000, // 自动刷新间隔（毫秒）
  MAX_QUERY_HISTORY: 50,   // 最大查询历史记录数
  DEFAULT_CHART_HEIGHT: 400, // 默认图表高度
  DEBOUNCE_DELAY: 300,     // 防抖延迟（毫秒）
};