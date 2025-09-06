import React, { useState, useEffect } from 'react';
import { Card, Row, Col, Select, Input, Divider, Button, Space, message } from 'antd';
import { SearchOutlined, ReloadOutlined, FullscreenOutlined } from '@ant-design/icons';
import StockChart from '@/components/StockChart';
import { StockService } from '@/services/stockService';
import { useAppStore } from '@/store';
import { formatStockCode, debounce } from '@/utils';
import type { KlineData, StockInfo } from '@/types';
import './ChartPage.css';

const { Option } = Select;
const { Search } = Input;

const ChartPage: React.FC = () => {
  const [stockList, setStockList] = useState<StockInfo[]>([]);
  const [klineData, setKlineData] = useState<KlineData[]>([]);
  const [loading, setLoading] = useState(false);
  const [searchLoading, setSearchLoading] = useState(false);
  const { selectedStock, setSelectedStock } = useAppStore();

  useEffect(() => {
    loadDefaultStockList();
  }, []);

  useEffect(() => {
    if (selectedStock) {
      loadKlineData(selectedStock.stock_code);
    }
  }, [selectedStock]);

  const loadDefaultStockList = async () => {
    try {
      setSearchLoading(true);
      const response = await StockService.searchStocks({ limit: 50 });
      setStockList(response.stocks);
      
      // 如果没有选中股票，默认选择第一个
      if (!selectedStock && response.stocks.length > 0) {
        setSelectedStock(response.stocks[0]);
      }
    } catch (error) {
      console.error('Failed to load stock list:', error);
      message.error('加载股票列表失败');
    } finally {
      setSearchLoading(false);
    }
  };

  const handleStockSearch = debounce(async (value: string) => {
    if (!value.trim()) {
      loadDefaultStockList();
      return;
    }

    try {
      setSearchLoading(true);
      const response = await StockService.searchStocks({ 
        query: value,
        limit: 20 
      });
      setStockList(response.stocks);
    } catch (error) {
      console.error('Stock search failed:', error);
      message.error('股票搜索失败');
    } finally {
      setSearchLoading(false);
    }
  }, 500);

  const loadKlineData = async (stockCode: string) => {
    try {
      setLoading(true);
      const response = await StockService.getKlineData(
        stockCode,
        { start_date: '2023-01-01' }, // 获取近一年数据
        250 // 限制250个交易日
      );
      
      // 转换数据格式
      const formattedData: KlineData[] = response.data.map((item: any) => ({
        date: item.date,
        open: item.open,
        high: item.high,
        low: item.low,
        close: item.close,
        volume: item.volume,
        amount: item.amount || 0,
        // 添加技术指标数据
        ...Object.fromEntries(
          Object.entries(item).filter(([key]) => 
            ['ma5', 'ma10', 'ma20', 'rsi', 'macd', 'volatility', 'atr'].includes(key)
          )
        )
      }));
      
      setKlineData(formattedData);
    } catch (error) {
      console.error('Failed to load kline data:', error);
      message.error('加载K线数据失败');
      setKlineData([]);
    } finally {
      setLoading(false);
    }
  };

  const handleStockSelect = (stockCode: string) => {
    const stock = stockList.find(s => s.stock_code === stockCode);
    if (stock) {
      setSelectedStock(stock);
    }
  };

  const handleRefresh = () => {
    if (selectedStock) {
      loadKlineData(selectedStock.stock_code);
    }
  };

  const handleFullscreen = () => {
    // 这里可以实现全屏功能
    message.info('全屏功能开发中...');
  };

  return (
    <div className="chart-page">
      {/* 页面标题和控制栏 */}
      <Card size="small" className="chart-controls">
        <Row gutter={16} align="middle">
          <Col xs={24} sm={12} md={8}>
            <div className="stock-selector">
              <span className="selector-label">选择股票：</span>
              <Select
                showSearch
                value={selectedStock?.stock_code}
                placeholder="搜索股票代码或名称"
                style={{ width: '100%' }}
                loading={searchLoading}
                filterOption={false}
                onSearch={handleStockSearch}
                onChange={handleStockSelect}
                optionFilterProp="children"
              >
                {stockList.map(stock => (
                  <Option key={stock.stock_code} value={stock.stock_code}>
                    <Space>
                      <span>{formatStockCode(stock.stock_code)}</span>
                      <span>{stock.stock_name}</span>
                    </Space>
                  </Option>
                ))}
              </Select>
            </div>
          </Col>
          
          <Col xs={24} sm={12} md={8}>
            <Search
              placeholder="快速搜索股票"
              onSearch={handleStockSearch}
              style={{ width: '100%' }}
              enterButton
            />
          </Col>
          
          <Col xs={24} md={8}>
            <div className="chart-actions">
              <Space>
                <Button 
                  icon={<ReloadOutlined />} 
                  onClick={handleRefresh}
                  loading={loading}
                >
                  刷新数据
                </Button>
                <Button 
                  icon={<FullscreenOutlined />} 
                  onClick={handleFullscreen}
                >
                  全屏
                </Button>
              </Space>
            </div>
          </Col>
        </Row>
      </Card>

      {/* 股票信息卡片 */}
      {selectedStock && (
        <Card size="small" className="stock-info-card">
          <Row gutter={16}>
            <Col xs={12} sm={6}>
              <div className="info-item">
                <span className="info-label">股票代码：</span>
                <span className="info-value">{formatStockCode(selectedStock.stock_code)}</span>
              </div>
            </Col>
            <Col xs={12} sm={6}>
              <div className="info-item">
                <span className="info-label">股票名称：</span>
                <span className="info-value">{selectedStock.stock_name}</span>
              </div>
            </Col>
            <Col xs={12} sm={6}>
              <div className="info-item">
                <span className="info-label">所属市场：</span>
                <span className="info-value">{selectedStock.market}</span>
              </div>
            </Col>
            <Col xs={12} sm={6}>
              <div className="info-item">
                <span className="info-label">行业分类：</span>
                <span className="info-value">{selectedStock.sector || '--'}</span>
              </div>
            </Col>
          </Row>
        </Card>
      )}

      <Divider style={{ margin: '16px 0' }} />

      {/* K线图表 */}
      <div className="chart-container">
        {selectedStock ? (
          <StockChart
            data={klineData}
            stockCode={selectedStock.stock_code}
            stockName={selectedStock.stock_name}
            loading={loading}
            height={500}
          />
        ) : (
          <Card className="empty-chart">
            <div className="empty-state">
              <SearchOutlined style={{ fontSize: '48px', color: '#d9d9d9' }} />
              <p>请选择一只股票开始分析</p>
            </div>
          </Card>
        )}
      </div>

      {/* 数据统计 */}
      {klineData.length > 0 && (
        <Card size="small" className="chart-stats">
          <Row gutter={16}>
            <Col xs={12} sm={6}>
              <div className="stat-item">
                <span className="stat-label">数据条数：</span>
                <span className="stat-value">{klineData.length}</span>
              </div>
            </Col>
            <Col xs={12} sm={6}>
              <div className="stat-item">
                <span className="stat-label">最新收盘：</span>
                <span className="stat-value">
                  {klineData[klineData.length - 1]?.close?.toFixed(2) || '--'}
                </span>
              </div>
            </Col>
            <Col xs={12} sm={6}>
              <div className="stat-item">
                <span className="stat-label">最高价：</span>
                <span className="stat-value">
                  {Math.max(...klineData.map(d => d.high)).toFixed(2)}
                </span>
              </div>
            </Col>
            <Col xs={12} sm={6}>
              <div className="stat-item">
                <span className="stat-label">最低价：</span>
                <span className="stat-value">
                  {Math.min(...klineData.map(d => d.low)).toFixed(2)}
                </span>
              </div>
            </Col>
          </Row>
        </Card>
      )}
    </div>
  );
};

export default ChartPage;