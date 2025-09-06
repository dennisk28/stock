import React, { useState } from 'react';
import { Row, Col, Card, Statistic, Alert, Space } from 'antd';
import { 
  StockOutlined, 
  RiseOutlined, 
  SearchOutlined,
  BarChartOutlined 
} from '@ant-design/icons';
import NaturalLanguageInput from '@/components/NaturalLanguageInput';
import StockResultTable from '@/components/StockResultTable';
import { StockService } from '@/services/stockService';
import { useQueryStore } from '@/store';
import type { StockQueryResult } from '@/types';
import toast from 'react-hot-toast';
import './QueryPage.css';

const QueryPage: React.FC = () => {
  const [queryResults, setQueryResults] = useState<StockQueryResult[]>([]);
  const [loading, setLoading] = useState(false);
  const [queryStats, setQueryStats] = useState<any>(null);
  const { setCurrentQuery, setQueryResults, setQueryStats, setIsQuerying } = useQueryStore();

  const handleQuery = async (query: string) => {
    setLoading(true);
    setIsQuerying(true);
    setCurrentQuery(query);
    
    const startTime = Date.now();
    
    try {
      const results = await StockService.naturalLanguageQuery({ query });
      const executionTime = Date.now() - startTime;
      
      setQueryResults(results);
      setQueryResults(results);
      
      const stats = {
        total_results: results.length,
        execution_time_ms: executionTime,
        query_conditions: query
      };
      setQueryStats(stats);
      setQueryStats(stats);
      
      toast.success(`查询完成，找到 ${results.length} 只股票`);
      
    } catch (error: any) {
      console.error('Query failed:', error);
      toast.error(error.message || '查询失败，请稍后重试');
      setQueryResults([]);
      setQueryStats(null);
    } finally {
      setLoading(false);
      setIsQuerying(false);
    }
  };

  const handleStockClick = (stock: StockQueryResult) => {
    // 可以导航到股票详情页或打开图表
    toast.info(`点击了股票: ${stock.stock_name} (${stock.stock_code})`);
  };

  return (
    <div className="query-page">
      {/* 页面标题和统计 */}
      <div className="page-header">
        <Row gutter={16} className="stats-row">
          <Col xs={12} sm={6}>
            <Card size="small">
              <Statistic
                title="今日查询"
                value={156}
                prefix={<SearchOutlined />}
                valueStyle={{ color: '#3f8600' }}
              />
            </Card>
          </Col>
          <Col xs={12} sm={6}>
            <Card size="small">
              <Statistic
                title="活跃股票"
                value={4251}
                prefix={<StockOutlined />}
                valueStyle={{ color: '#1890ff' }}
              />
            </Card>
          </Col>
          <Col xs={12} sm={6}>
            <Card size="small">
              <Statistic
                title="技术指标"
                value={28}
                prefix={<BarChartOutlined />}
                valueStyle={{ color: '#722ed1' }}
              />
            </Card>
          </Col>
          <Col xs={12} sm={6}>
            <Card size="small">
              <Statistic
                title="成功率"
                value={98.5}
                prefix={<RiseOutlined />}
                suffix="%"
                valueStyle={{ color: '#cf1322' }}
              />
            </Card>
          </Col>
        </Row>
      </div>

      {/* 查询输入区域 */}
      <div className="query-section">
        <NaturalLanguageInput onQuery={handleQuery} loading={loading} />
        
        {/* 查询提示 */}
        <Alert
          message="查询提示"
          description={
            <div>
              <div>• 支持自然语言查询，如："最近5天波动率排名前10的股票"</div>
              <div>• 可以组合多个条件，如："RSI小于30且MACD金叉的股票"</div>
              <div>• 支持时间范围筛选，如："昨天突破20日均线的股票"</div>
            </div>
          }
          type="info"
          showIcon
          style={{ marginBottom: 16 }}
        />
      </div>

      {/* 查询结果统计 */}
      {queryStats && (
        <Card size="small" className="results-stats">
          <Space>
            <span>查询结果：{queryStats.total_results} 只股票</span>
            <span>•</span>
            <span>执行时间：{queryStats.execution_time_ms}ms</span>
            <span>•</span>
            <span>查询条件：{queryStats.query_conditions}</span>
          </Space>
        </Card>
      )}

      {/* 查询结果表格 */}
      <div className="results-section">
        <StockResultTable
          data={queryResults}
          loading={loading}
          onStockClick={handleStockClick}
        />
      </div>
    </div>
  );
};

export default QueryPage;