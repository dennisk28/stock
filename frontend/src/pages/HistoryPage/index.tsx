import React, { useState, useEffect } from 'react';
import { Card, Table, Button, Space, Tag, Typography, DatePicker, Input, Row, Col } from 'antd';
import { DeleteOutlined, SearchOutlined, ReloadOutlined, EyeOutlined } from '@ant-design/icons';
import type { ColumnsType } from 'antd/es/table';
import { useAppStore, useQueryStore } from '@/store';
import { formatDate } from '@/utils';
import type { QueryHistory } from '@/types';
import { useNavigate } from 'react-router-dom';
import './HistoryPage.css';

const { Text, Title } = Typography;
const { RangePicker } = DatePicker;
const { Search } = Input;

const HistoryPage: React.FC = () => {
  const navigate = useNavigate();
  const { queryHistory, clearQueryHistory } = useAppStore();
  const { setCurrentQuery } = useQueryStore();
  const [filteredHistory, setFilteredHistory] = useState<QueryHistory[]>([]);
  const [searchText, setSearchText] = useState('');
  const [dateRange, setDateRange] = useState<[any, any] | null>(null);

  useEffect(() => {
    filterHistory();
  }, [queryHistory, searchText, dateRange]);

  const filterHistory = () => {
    let filtered = [...queryHistory];

    // 按查询内容筛选
    if (searchText) {
      filtered = filtered.filter(item => 
        item.query.toLowerCase().includes(searchText.toLowerCase())
      );
    }

    // 按日期范围筛选
    if (dateRange && dateRange[0] && dateRange[1]) {
      filtered = filtered.filter(item => {
        const itemDate = new Date(item.timestamp);
        return itemDate >= dateRange[0].toDate() && itemDate <= dateRange[1].toDate();
      });
    }

    // 按时间倒序排列
    filtered.sort((a, b) => new Date(b.timestamp).getTime() - new Date(a.timestamp).getTime());

    setFilteredHistory(filtered);
  };

  const handleRerunQuery = (query: string) => {
    setCurrentQuery(query);
    navigate('/query', { state: { initialQuery: query } });
  };

  const handleViewDetails = (record: QueryHistory) => {
    // 这里可以打开详情模态框或导航到详情页
    console.log('View details for:', record);
  };

  const handleDeleteHistory = (id: string) => {
    // 实现删除单条历史记录的逻辑
    console.log('Delete history:', id);
  };

  const handleClearAllHistory = () => {
    clearQueryHistory();
  };

  const handleSearch = (value: string) => {
    setSearchText(value);
  };

  const handleDateRangeChange = (dates: any) => {
    setDateRange(dates);
  };

  const getResultStatus = (resultCount: number) => {
    if (resultCount === 0) {
      return <Tag color="default">无结果</Tag>;
    } else if (resultCount < 10) {
      return <Tag color="orange">少量结果</Tag>;
    } else if (resultCount < 50) {
      return <Tag color="blue">中等结果</Tag>;
    } else {
      return <Tag color="green">大量结果</Tag>;
    }
  };

  const getExecutionTimeStatus = (executionTime: number) => {
    if (executionTime < 1000) {
      return <Tag color="green">快速</Tag>;
    } else if (executionTime < 3000) {
      return <Tag color="blue">正常</Tag>;
    } else {
      return <Tag color="orange">较慢</Tag>;
    }
  };

  const columns: ColumnsType<QueryHistory> = [
    {
      title: '查询内容',
      dataIndex: 'query',
      key: 'query',
      width: '40%',
      render: (query: string, record) => (
        <div className="query-content">
          <Text className="query-text" title={query}>
            {query.length > 50 ? `${query.substring(0, 50)}...` : query}
          </Text>
          <div className="query-actions">
            <Button 
              type="link" 
              size="small" 
              onClick={() => handleRerunQuery(query)}
            >
              重新执行
            </Button>
          </div>
        </div>
      ),
    },
    {
      title: '执行时间',
      dataIndex: 'timestamp',
      key: 'timestamp',
      width: '15%',
      render: (timestamp: string) => (
        <Text type="secondary">
          {formatDate(timestamp, 'YYYY-MM-DD HH:mm:ss')}
        </Text>
      ),
      sorter: (a, b) => new Date(a.timestamp).getTime() - new Date(b.timestamp).getTime(),
    },
    {
      title: '结果数量',
      dataIndex: 'result_count',
      key: 'result_count',
      width: '12%',
      render: (count: number) => (
        <Space>
          <Text strong>{count}</Text>
          {getResultStatus(count)}
        </Space>
      ),
      sorter: (a, b) => a.result_count - b.result_count,
    },
    {
      title: '耗时',
      dataIndex: 'execution_time',
      key: 'execution_time',
      width: '10%',
      render: (time: number) => (
        <Space>
          <Text>{time}ms</Text>
          {getExecutionTimeStatus(time)}
        </Space>
      ),
      sorter: (a, b) => a.execution_time - b.execution_time,
    },
    {
      title: '操作',
      key: 'action',
      width: '13%',
      render: (_, record) => (
        <Space size="small">
          <Button 
            type="text" 
            icon={<EyeOutlined />} 
            size="small"
            onClick={() => handleViewDetails(record)}
          >
            详情
          </Button>
          <Button 
            type="text" 
            icon={<DeleteOutlined />} 
            size="small"
            danger
            onClick={() => handleDeleteHistory(record.id)}
          >
            删除
          </Button>
        </Space>
      ),
    },
  ];

  return (
    <div className="history-page">
      <Card className="history-header">
        <div className="page-title-section">
          <Title level={3}>查询历史</Title>
          <Text type="secondary">
            查看和管理您的历史查询记录，快速重复执行之前的查询
          </Text>
        </div>

        <div className="history-controls">
          <Row gutter={16} align="middle">
            <Col xs={24} sm={12} md={8}>
              <Search
                placeholder="搜索查询内容"
                onSearch={handleSearch}
                onChange={(e) => setSearchText(e.target.value)}
                allowClear
              />
            </Col>
            <Col xs={24} sm={12} md={8}>
              <RangePicker
                style={{ width: '100%' }}
                onChange={handleDateRangeChange}
                placeholder={['开始日期', '结束日期']}
              />
            </Col>
            <Col xs={24} md={8}>
              <Space className="action-buttons">
                <Button 
                  icon={<ReloadOutlined />}
                  onClick={filterHistory}
                >
                  刷新
                </Button>
                <Button 
                  danger 
                  onClick={handleClearAllHistory}
                  disabled={queryHistory.length === 0}
                >
                  清空历史
                </Button>
              </Space>
            </Col>
          </Row>
        </div>
      </Card>

      <Card className="history-table-card">
        <div className="table-header">
          <div className="table-info">
            <Text type="secondary">
              共找到 {filteredHistory.length} 条查询记录
            </Text>
          </div>
        </div>

        <Table
          columns={columns}
          dataSource={filteredHistory}
          rowKey="id"
          pagination={{
            showSizeChanger: true,
            showQuickJumper: true,
            showTotal: (total, range) => 
              `第 ${range[0]}-${range[1]} 条/共 ${total} 条`,
            pageSizeOptions: ['10', '20', '50', '100'],
            defaultPageSize: 20,
          }}
          scroll={{ x: true }}
          locale={{
            emptyText: (
              <div className="empty-state">
                <SearchOutlined style={{ fontSize: '48px', color: '#d9d9d9' }} />
                <p>暂无查询历史记录</p>
                <Button 
                  type="primary" 
                  onClick={() => navigate('/query')}
                >
                  开始查询
                </Button>
              </div>
            )
          }}
          className="history-table"
        />
      </Card>

      {/* 统计信息 */}
      {queryHistory.length > 0 && (
        <Card size="small" className="history-stats">
          <Row gutter={16}>
            <Col xs={12} sm={6}>
              <div className="stat-item">
                <div className="stat-value">{queryHistory.length}</div>
                <div className="stat-label">总查询次数</div>
              </div>
            </Col>
            <Col xs={12} sm={6}>
              <div className="stat-item">
                <div className="stat-value">
                  {Math.round(queryHistory.reduce((sum, item) => sum + item.execution_time, 0) / queryHistory.length)}ms
                </div>
                <div className="stat-label">平均耗时</div>
              </div>
            </Col>
            <Col xs={12} sm={6}>
              <div className="stat-item">
                <div className="stat-value">
                  {Math.round(queryHistory.reduce((sum, item) => sum + item.result_count, 0) / queryHistory.length)}
                </div>
                <div className="stat-label">平均结果数</div>
              </div>
            </Col>
            <Col xs={12} sm={6}>
              <div className="stat-item">
                <div className="stat-value">
                  {Math.round((queryHistory.filter(item => item.result_count > 0).length / queryHistory.length) * 100)}%
                </div>
                <div className="stat-label">成功率</div>
              </div>
            </Col>
          </Row>
        </Card>
      )}
    </div>
  );
};

export default HistoryPage;