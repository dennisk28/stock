# 自然语言驱动选股系统需求文档

## 项目概述

开发一个基于自然语言描述的智能选股系统，用户可以通过自然语言描述股票特征来筛选股票，如"最近5天日内波动率排名前十的股票"、"昨天突破20日均线的股票"等。系统支持多种技术指标，允许自定义新指标，并能处理复杂的条件组合查询。

## 技术栈

- **前端**: React + TypeScript
- **后端**: Python (FastAPI/Flask)
- **数据库**: ClickHouse
- **AI**: LLM集成（用于自然语言解析）
- **数据处理**: pandas, numpy, talib等量化库

## 系统架构

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Web Frontend  │◄──►│   Backend API    │◄──►│   ClickHouse    │
│                 │    │                  │    │                 │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌──────────────────┐
                       │ Data Processing  │
                       │     Module       │
                       └──────────────────┘
                                │
                                ▼
                       ┌──────────────────┐
                       │  Data Sources    │
                       │ (Files/Providers)│
                       └──────────────────┘
```

## 模块详细设计

### 模块一：数据处理模块 (Data Processing Module)

**功能描述**：
- 从指定数据源获取A股股票的日级别和分钟级别交易数据
- 计算各种技术指标
- 将处理后的数据存入ClickHouse数据库

**技术要求**：
- 支持多种数据源：
  - 文件系统：目录结构为 `data/{stock_code}.csv`
  - 数据供应商API接口
- 数据格式支持：日K线、分钟K线
- 数据字段：开盘价、收盘价、最高价、最低价、成交量、成交额等

**核心功能**：
1. **数据获取器 (Data Fetcher)**
   ```python
   class DataFetcher:
       def fetch_from_files(self, stock_code: str, date_range: tuple)
       def fetch_from_api(self, stock_code: str, date_range: tuple)
   ```

2. **数据处理器 (Data Processor)**
   ```python
   class DataProcessor:
       def process_daily_data(self, raw_data: DataFrame) -> DataFrame
       def process_minute_data(self, raw_data: DataFrame) -> DataFrame
       def calculate_indicators(self, data: DataFrame) -> DataFrame
   ```

3. **数据存储器 (Data Storage)**
   ```python
   class ClickHouseStorage:
       def save_daily_data(self, data: DataFrame, stock_code: str)
       def save_minute_data(self, data: DataFrame, stock_code: str)
   ```

**数据库表设计**：
```sql
-- 日K线数据表
CREATE TABLE daily_kline (
    stock_code String,
    date Date,
    open Float64,
    high Float64,
    low Float64,
    close Float64,
    volume UInt64,
    amount Float64,
    -- 技术指标字段
    ma5 Float64,
    ma10 Float64,
    ma20 Float64,
    rsi Float64,
    macd Float64,
    -- ... 其他指标
) ENGINE = MergeTree()
ORDER BY (stock_code, date);

-- 分钟K线数据表
CREATE TABLE minute_kline (
    stock_code String,
    datetime DateTime,
    open Float64,
    high Float64,
    low Float64,
    close Float64,
    volume UInt64,
    amount Float64
) ENGINE = MergeTree()
ORDER BY (stock_code, datetime);
```

### 模块二：指标计算库 (Indicator Library)

**功能描述**：
- 提供常用技术指标计算
- 支持自定义指标
- 指标参数可配置

**核心指标类别**：

1. **趋势指标**
   - 移动平均线 (MA, EMA, WMA)
   - 布林带 (Bollinger Bands)
   - 抛物线SAR

2. **动量指标**
   - RSI (相对强弱指数)
   - MACD
   - 随机指标 (KDJ)

3. **波动率指标**
   - 日内波动率
   - ATR (平均真实波动幅度)
   - 波动率排名

4. **成交量指标**
   - OBV (能量潮)
   - 成交量移动平均

**指标管理系统**：
```python
class IndicatorManager:
    def register_indicator(self, name: str, calculator: Callable)
    def calculate_indicator(self, name: str, data: DataFrame, **params) -> Series
    def get_available_indicators(self) -> List[str]
    
class CustomIndicator:
    def __init__(self, name: str, formula: str, params: Dict)
    def calculate(self, data: DataFrame) -> Series
```

### 模块三：API服务模块 (API Server)

**功能描述**：
- 提供RESTful API接口
- 集成LLM进行自然语言解析
- 将自然语言转换为数据库查询

**API接口设计**：

```python
# FastAPI路由示例
@app.post("/api/query/natural-language")
async def natural_language_query(query: NaturalLanguageQuery):
    """自然语言查询股票"""
    pass

@app.get("/api/stocks/{stock_code}/kline")
async def get_kline_data(stock_code: str, date_range: DateRange):
    """获取K线数据"""
    pass

@app.post("/api/stocks/similar-patterns")
async def find_similar_patterns(pattern_query: PatternQuery):
    """查找相似K线形态"""
    pass

@app.get("/api/indicators")
async def list_indicators():
    """获取可用指标列表"""
    pass
```

**自然语言解析引擎**：
```python
class NLQueryParser:
    def parse_query(self, query: str) -> QueryConditions
    def extract_conditions(self, query: str) -> List[Condition]
    def generate_sql(self, conditions: QueryConditions) -> str
    
class QueryConditions:
    indicators: List[str]
    time_range: TimeRange
    filters: List[Filter]
    sort_by: Optional[str]
    limit: Optional[int]
```

### 模块四：前端UI模块 (Web Frontend)

**功能描述**：
- 数据管理控制台
- 自然语言查询界面
- 股票K线图表显示
- 相似K线形态对比

**页面结构**：

1. **管理控制台 (Manage Console)**
   - 数据源配置
   - 数据导入管理
   - 指标管理
   - 系统监控

2. **自然语言查询界面**
   ```typescript
   interface QueryInterface {
     query: string;
     results: StockResult[];
     filters: FilterOptions;
   }
   
   interface StockResult {
     stockCode: string;
     stockName: string;
     matchScore: number;
     indicators: IndicatorValue[];
   }
   ```

3. **K线图表组件**
   - 基于ECharts或TradingView
   - 支持多种技术指标叠加
   - 交互式操作 (缩放、平移)

4. **相似形态对比界面**
   ```typescript
   interface PatternComparison {
     baseStock: StockInfo;
     baseDate: string;
     similarPatterns: SimilarPattern[];
   }
   
   interface SimilarPattern {
     stockCode: string;
     date: string;
     similarity: number;
     klineData: KlineData[];
   }
   ```

## 核心功能需求

### 1. 自然语言查询示例

**查询示例**：
- "最近5天日内波动率排名前十的股票"
- "昨天突破20日均线的股票"
- "RSI小于30且MACD金叉的股票"
- "成交量放大3倍以上的股票"

**解析流程**：
```
自然语言输入 → LLM解析 → 结构化条件 → SQL查询 → 结果返回
```

### 2. 指标条件组合

支持复杂的条件组合：
- AND/OR逻辑组合
- 数值比较 (>, <, =, between)
- 排名筛选 (top N, bottom N)
- 时间范围限定

### 3. 相似形态匹配

**算法要求**：
- K线形态相似度计算
- 支持多种相似度算法 (欧几里得距离、余弦相似度等)
- 可配置匹配参数 (时间窗口、相似度阈值)

## 数据要求

### 股票数据
- **数据范围**: A股全市场股票
- **数据频率**: 日K线、分钟K线
- **历史深度**: 至少3年历史数据
- **实时性**: 支持T+1数据更新

### 数据质量
- 数据完整性检查
- 异常数据处理
- 前复权处理
- 停牌数据标记

## 性能要求

### 查询性能
- 自然语言查询响应时间 < 3秒
- K线数据加载时间 < 1秒
- 相似形态匹配 < 5秒

### 并发性能
- 支持100个并发查询
- 数据处理支持多进程并行

### 存储性能
- ClickHouse集群部署
- 数据分区优化
- 索引策略优化

## 扩展性设计

### 指标扩展
- 插件化指标系统
- 支持Python脚本自定义指标
- 指标参数配置界面

### 数据源扩展
- 支持多种数据格式 (CSV, JSON, Parquet)
- 支持多种数据供应商接口
- 实时数据流接入

### AI模型扩展
- 支持多种LLM模型
- 模型效果评估
- 查询意图理解优化

## 部署架构

### 开发环境
```
Frontend (React) → Backend (Python) → ClickHouse (Docker)
```

### 生产环境
```
Load Balancer → Frontend Cluster → API Gateway → Backend Cluster → ClickHouse Cluster
```

## 项目里程碑

### Phase 1: 基础框架 (4周)
- [ ] 项目框架搭建
- [ ] 数据库表设计
- [ ] 基础API接口
- [ ] 前端基础页面

### Phase 2: 数据处理 (3周)
- [ ] 数据获取模块
- [ ] 基础指标计算
- [ ] 数据存储优化

### Phase 3: 查询引擎 (4周)
- [ ] 自然语言解析
- [ ] SQL生成引擎
- [ ] 查询优化

### Phase 4: 前端功能 (3周)
- [ ] 查询界面开发
- [ ] K线图表集成
- [ ] 相似形态对比

### Phase 5: 优化部署 (2周)
- [ ] 性能优化
- [ ] 部署配置
- [ ] 测试验证

## 风险评估

### 技术风险
- LLM解析准确性
- ClickHouse查询性能
- 大数据量处理

### 数据风险
- 数据源稳定性
- 数据质量问题
- 实时性要求

### 解决方案
- 多模型集成提高解析准确性
- 数据库分区和索引优化
- 数据质量监控和清洗流程

## 验收标准

1. **功能完整性**: 所有核心功能正常运行
2. **性能指标**: 满足性能要求
3. **数据准确性**: 指标计算准确，查询结果正确
4. **用户体验**: 界面友好，操作流畅
5. **系统稳定性**: 7x24小时稳定运行