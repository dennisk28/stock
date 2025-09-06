import dayjs from 'dayjs';

// 格式化日期
export const formatDate = (date: string | Date, format: string = 'YYYY-MM-DD'): string => {
  return dayjs(date).format(format);
};

// 格式化数字
export const formatNumber = (
  num: number | null | undefined,
  options: {
    decimals?: number;
    unit?: string;
    showSign?: boolean;
    percentage?: boolean;
  } = {}
): string => {
  if (num === null || num === undefined || isNaN(num)) {
    return '--';
  }

  const { decimals = 2, unit = '', showSign = false, percentage = false } = options;
  
  let formatted: string;
  
  if (percentage) {
    formatted = (num * 100).toFixed(decimals) + '%';
  } else {
    formatted = num.toFixed(decimals);
  }
  
  if (showSign && num > 0) {
    formatted = '+' + formatted;
  }
  
  return formatted + unit;
};

// 格式化大数字（万、亿）
export const formatLargeNumber = (num: number): string => {
  if (Math.abs(num) >= 100000000) {
    return (num / 100000000).toFixed(2) + '亿';
  } else if (Math.abs(num) >= 10000) {
    return (num / 10000).toFixed(2) + '万';
  } else {
    return num.toString();
  }
};

// 获取涨跌颜色
export const getTrendColor = (value: number): string => {
  if (value > 0) return '#f5222d'; // 红色（涨）
  if (value < 0) return '#52c41a'; // 绿色（跌）
  return '#666666'; // 灰色（平）
};

// 获取时间范围的开始日期
export const getTimeRangeStartDate = (range: string): string => {
  const today = dayjs();
  
  switch (range) {
    case '1M':
      return today.subtract(1, 'month').format('YYYY-MM-DD');
    case '3M':
      return today.subtract(3, 'month').format('YYYY-MM-DD');
    case '6M':
      return today.subtract(6, 'month').format('YYYY-MM-DD');
    case '1Y':
      return today.subtract(1, 'year').format('YYYY-MM-DD');
    case 'ALL':
      return '2020-01-01'; // 默认最早日期
    default:
      return today.subtract(3, 'month').format('YYYY-MM-DD');
  }
};

// 防抖函数
export const debounce = <T extends (...args: any[]) => any>(
  func: T,
  wait: number
): ((...args: Parameters<T>) => void) => {
  let timeout: NodeJS.Timeout;
  
  return (...args: Parameters<T>) => {
    clearTimeout(timeout);
    timeout = setTimeout(() => func.apply(null, args), wait);
  };
};

// 节流函数
export const throttle = <T extends (...args: any[]) => any>(
  func: T,
  limit: number
): ((...args: Parameters<T>) => void) => {
  let inThrottle: boolean;
  
  return (...args: Parameters<T>) => {
    if (!inThrottle) {
      func.apply(null, args);
      inThrottle = true;
      setTimeout(() => inThrottle = false, limit);
    }
  };
};

// 生成随机ID
export const generateId = (): string => {
  return Math.random().toString(36).substr(2, 9);
};

// 深拷贝对象
export const deepClone = <T>(obj: T): T => {
  if (obj === null || typeof obj !== 'object') {
    return obj;
  }
  
  if (obj instanceof Date) {
    return new Date(obj.getTime()) as unknown as T;
  }
  
  if (obj instanceof Array) {
    return obj.map(item => deepClone(item)) as unknown as T;
  }
  
  if (typeof obj === 'object') {
    const cloned = {} as T;
    Object.keys(obj).forEach(key => {
      (cloned as any)[key] = deepClone((obj as any)[key]);
    });
    return cloned;
  }
  
  return obj;
};

// 检查是否为有效的股票代码
export const isValidStockCode = (code: string): boolean => {
  // A股股票代码格式：6位数字
  return /^\d{6}$/.test(code);
};

// 获取市场标识
export const getMarketFromCode = (code: string): 'SH' | 'SZ' | '' => {
  if (!isValidStockCode(code)) return '';
  
  if (code.startsWith('6')) return 'SH'; // 上交所
  if (code.startsWith('0') || code.startsWith('2') || code.startsWith('3')) return 'SZ'; // 深交所
  
  return '';
};

// 股票代码格式化显示
export const formatStockCode = (code: string): string => {
  const market = getMarketFromCode(code);
  return market ? `${market}.${code}` : code;
};

// 计算涨跌幅
export const calculateChangeRate = (current: number, previous: number): number => {
  if (previous === 0) return 0;
  return ((current - previous) / previous) * 100;
};

// 本地存储工具
export const storage = {
  get: <T>(key: string, defaultValue?: T): T | undefined => {
    try {
      const item = localStorage.getItem(key);
      return item ? JSON.parse(item) : defaultValue;
    } catch {
      return defaultValue;
    }
  },
  
  set: <T>(key: string, value: T): void => {
    try {
      localStorage.setItem(key, JSON.stringify(value));
    } catch (error) {
      console.error('Failed to save to localStorage:', error);
    }
  },
  
  remove: (key: string): void => {
    try {
      localStorage.removeItem(key);
    } catch (error) {
      console.error('Failed to remove from localStorage:', error);
    }
  }
};

// 导出所有工具函数
export * from './constants';