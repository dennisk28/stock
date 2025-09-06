import React, { useState, useEffect } from 'react';
import { Row, Col, Card, Typography, Button, Space, Divider, List, Tag } from 'antd';
import { 
  RocketOutlined, 
  TrophyOutlined, 
  BulbOutlined,
  ArrowRightOutlined,
  SearchOutlined,
  BarChartOutlined,
  DatabaseOutlined
} from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { StockService } from '@/services/stockService';
import { QUERY_EXAMPLES } from '@/utils';
import './HomePage.css';

const { Title, Paragraph, Text } = Typography;

const HomePage: React.FC = () => {
  const navigate = useNavigate();
  const [systemStats, setSystemStats] = useState({
    total_stocks: 4251,
    active_indicators: 28,
    daily_queries: 156,
    success_rate: 98.5
  });

  useEffect(() => {
    // 加载系统统计数据
    loadSystemStats();
  }, []);

  const loadSystemStats = async () => {
    try {
      const stats = await StockService.getQueryStats();
      // 这里可以处理统计数据
    } catch (error) {
      console.error('Failed to load system stats:', error);
    }
  };

  const handleQuickStart = () => {
    navigate('/query');
  };

  const handleExampleQuery = (example: string) => {
    navigate('/query', { state: { initialQuery: example } });
  };

  const features = [
    {
      icon: <SearchOutlined style={{ fontSize: '32px', color: '#1890ff' }} />,
      title: '自然语言查询',
      description: '使用中文自然语言描述查询条件，AI智能解析并执行',
      example: '最近5天波动率排名前10的股票'
    },
    {
      icon: <BarChartOutlined style={{ fontSize: '32px', color: '#52c41a' }} />,
      title: '技术指标分析',
      description: '内置28种技术指标，支持多指标组合分析',
      example: 'RSI小于30且MACD金叉的股票'
    },
    {
      icon: <DatabaseOutlined style={{ fontSize: '32px', color: '#722ed1' }} />,
      title: '海量数据支持',
      description: '覆盖A股全市场4251只股票，3年历史数据',
      example: '实时更新，毫秒级响应'
    }
  ];

  const recentUpdates = [
    {
      date: '2024-01-15',
      title: '新增相似形态匹配功能',
      description: '基于AI算法的K线形态相似度分析'
    },
    {
      date: '2024-01-10', 
      title: '优化查询性能',
      description: '查询响应时间提升50%，支持更复杂条件'
    },
    {
      date: '2024-01-05',
      title: '新增自定义指标',
      description: '支持用户自定义技术指标公式'
    }
  ];

  return (
    <div className="home-page">
      {/* 首页横幅 */}
      <div className="hero-section">
        <div className="hero-content">
          <div className="hero-text">
            <Title level={1} className="hero-title">
              自然语言驱动的
              <br />
              <span className="highlight">智能选股系统</span>
            </Title>
            <Paragraph className="hero-description">
              告别复杂的查询语法，用自然语言描述您的选股策略，
              AI智能解析并瞬间为您筛选出符合条件的股票。
            </Paragraph>
            <Space size="large" className="hero-actions">
              <Button 
                type="primary" 
                size="large" 
                icon={<RocketOutlined />}
                onClick={handleQuickStart}
                className="cta-button"
              >
                立即开始选股
              </Button>
              <Button 
                size="large" 
                icon={<BulbOutlined />}
                onClick={() => navigate('/chart')}
              >
                查看演示
              </Button>
            </Space>
          </div>
          
          <div className="hero-stats">
            <Row gutter={24}>
              <Col span={12}>
                <Card size="small" className="stat-card">
                  <Title level={3} className="stat-number">{systemStats.total_stocks.toLocaleString()}</Title>
                  <Text className="stat-label">覆盖股票</Text>
                </Card>
              </Col>
              <Col span={12}>
                <Card size="small" className="stat-card">
                  <Title level={3} className="stat-number">{systemStats.active_indicators}</Title>
                  <Text className="stat-label">技术指标</Text>
                </Card>
              </Col>
              <Col span={12}>
                <Card size="small" className="stat-card">
                  <Title level={3} className="stat-number">{systemStats.daily_queries}</Title>
                  <Text className="stat-label">日均查询</Text>
                </Card>
              </Col>
              <Col span={12}>
                <Card size="small" className="stat-card">
                  <Title level={3} className="stat-number">{systemStats.success_rate}%</Title>
                  <Text className="stat-label">成功率</Text>
                </Card>
              </Col>
            </Row>
          </div>
        </div>
      </div>

      {/* 核心功能 */}
      <div className="features-section">
        <div className="section-header">
          <Title level={2} className="section-title">
            <TrophyOutlined /> 核心功能
          </Title>
          <Paragraph className="section-description">
            强大的AI驱动选股工具，让投资决策更简单、更精准
          </Paragraph>
        </div>
        
        <Row gutter={[32, 32]} className="features-grid">
          {features.map((feature, index) => (
            <Col xs={24} md={8} key={index}>
              <Card className="feature-card" hoverable>
                <div className="feature-icon">{feature.icon}</div>
                <Title level={4}>{feature.title}</Title>
                <Paragraph>{feature.description}</Paragraph>
                <Tag color="blue" className="feature-example">
                  {feature.example}
                </Tag>
              </Card>
            </Col>
          ))}
        </Row>
      </div>

      {/* 查询示例 */}
      <div className="examples-section">
        <Row gutter={32}>
          <Col xs={24} lg={12}>
            <Card className="examples-card">
              <Title level={3} className="card-title">
                <BulbOutlined /> 查询示例
              </Title>
              <List
                size="small"
                dataSource={QUERY_EXAMPLES}
                renderItem={(example) => (
                  <List.Item className="example-item">
                    <Button 
                      type="link" 
                      onClick={() => handleExampleQuery(example)}
                      className="example-button"
                    >
                      "{example}"
                      <ArrowRightOutlined />
                    </Button>
                  </List.Item>
                )}
              />
            </Card>
          </Col>
          
          <Col xs={24} lg={12}>
            <Card className="updates-card">
              <Title level={3} className="card-title">
                最近更新
              </Title>
              <List
                size="small"
                dataSource={recentUpdates}
                renderItem={(update) => (
                  <List.Item>
                    <List.Item.Meta
                      title={
                        <Space>
                          <Text strong>{update.title}</Text>
                          <Text type="secondary" style={{ fontSize: '12px' }}>
                            {update.date}
                          </Text>
                        </Space>
                      }
                      description={update.description}
                    />
                  </List.Item>
                )}
              />
            </Card>
          </Col>
        </Row>
      </div>

      {/* 快速入门 */}
      <div className="getting-started-section">
        <Card className="getting-started-card">
          <div className="getting-started-content">
            <Title level={3}>准备开始您的投资分析之旅？</Title>
            <Paragraph>
              几秒钟内设置完成，立即体验AI智能选股的强大功能
            </Paragraph>
            <Button 
              type="primary" 
              size="large" 
              icon={<RocketOutlined />}
              onClick={handleQuickStart}
              className="cta-button"
            >
              开始选股
            </Button>
          </div>
        </Card>
      </div>
    </div>
  );
};

export default HomePage;