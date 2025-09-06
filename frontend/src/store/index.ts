import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import type { StockInfo, UserPreferences, QueryHistory } from '@/types';

// 应用全局状态
interface AppState {
  // 当前选中的股票
  selectedStock: StockInfo | null;
  setSelectedStock: (stock: StockInfo | null) => void;
  
  // 用户偏好设置
  userPreferences: UserPreferences;
  setUserPreferences: (preferences: Partial<UserPreferences>) => void;
  
  // 查询历史
  queryHistory: QueryHistory[];
  addQueryHistory: (query: QueryHistory) => void;
  clearQueryHistory: () => void;
  
  // 加载状态
  loading: boolean;
  setLoading: (loading: boolean) => void;
  
  // 侧边栏折叠状态
  sidebarCollapsed: boolean;
  setSidebarCollapsed: (collapsed: boolean) => void;
}

export const useAppStore = create<AppState>()(
  persist(
    (set, get) => ({
      // 初始状态
      selectedStock: null,
      userPreferences: {
        default_indicators: ['ma5', 'ma20', 'rsi', 'macd'],
        chart_theme: 'light',
        auto_refresh: false,
        refresh_interval: 30000,
      },
      queryHistory: [],
      loading: false,
      sidebarCollapsed: false,

      // Actions
      setSelectedStock: (stock) => set({ selectedStock: stock }),
      
      setUserPreferences: (preferences) => set((state) => ({
        userPreferences: { ...state.userPreferences, ...preferences }
      })),
      
      addQueryHistory: (query) => set((state) => ({
        queryHistory: [query, ...state.queryHistory.slice(0, 49)] // 保持最新50条
      })),
      
      clearQueryHistory: () => set({ queryHistory: [] }),
      
      setLoading: (loading) => set({ loading }),
      
      setSidebarCollapsed: (collapsed) => set({ sidebarCollapsed: collapsed }),
    }),
    {
      name: 'stock-app-storage',
      partialize: (state) => ({
        userPreferences: state.userPreferences,
        queryHistory: state.queryHistory,
        sidebarCollapsed: state.sidebarCollapsed,
      }),
    }
  )
);

// 查询状态管理
interface QueryState {
  currentQuery: string;
  queryResults: any[];
  queryStats: any;
  isQuerying: boolean;
  
  setCurrentQuery: (query: string) => void;
  setQueryResults: (results: any[]) => void;
  setQueryStats: (stats: any) => void;
  setIsQuerying: (querying: boolean) => void;
  clearQuery: () => void;
}

export const useQueryStore = create<QueryState>((set) => ({
  currentQuery: '',
  queryResults: [],
  queryStats: null,
  isQuerying: false,
  
  setCurrentQuery: (query) => set({ currentQuery: query }),
  setQueryResults: (results) => set({ queryResults: results }),
  setQueryStats: (stats) => set({ queryStats: stats }),
  setIsQuerying: (querying) => set({ isQuerying: querying }),
  clearQuery: () => set({
    currentQuery: '',
    queryResults: [],
    queryStats: null,
    isQuerying: false,
  }),
}));

// 图表状态管理
interface ChartState {
  selectedIndicators: string[];
  timeRange: '1M' | '3M' | '6M' | '1Y' | 'ALL';
  chartType: 'kline' | 'line';
  
  setSelectedIndicators: (indicators: string[]) => void;
  setTimeRange: (range: '1M' | '3M' | '6M' | '1Y' | 'ALL') => void;
  setChartType: (type: 'kline' | 'line') => void;
}

export const useChartStore = create<ChartState>((set) => ({
  selectedIndicators: ['ma5', 'ma20'],
  timeRange: '3M',
  chartType: 'kline',
  
  setSelectedIndicators: (indicators) => set({ selectedIndicators: indicators }),
  setTimeRange: (range) => set({ timeRange: range }),
  setChartType: (type) => set({ chartType: type }),
}));