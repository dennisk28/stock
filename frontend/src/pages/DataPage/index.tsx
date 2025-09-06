import React, { useState } from 'react';
import { Card, Button, Upload, Table, Progress, Alert, Space, Typography, Row, Col, Statistic, Tag } from 'antd';
import { UploadOutlined, ReloadOutlined, DatabaseOutlined, CheckCircleOutlined, ExclamationCircleOutlined } from '@ant-design/icons';
import type { UploadProps, ColumnsType } from 'antd/es/table';
import { StockService } from '@/services/stockService';
import './DataPage.css';

const { Title, Text } = Typography;
const { Dragger } = Upload;

interface DataItem {
  stock_code: string;
  stock_name: string;
  status: 'success' | 'error' | 'processing';
  message: string;
  data_count: number;
  last_update: string;
}

const DataPage: React.FC = () => {
  const [loading, setLoading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [dataStatus, setDataStatus] = useState<DataItem[]>([]);
  const [systemStats, setSystemStats] = useState({
    total_stocks: 4251,
    updated_today: 156,
    data_coverage: 98.5,
    last_sync: '2024-01-15 14:30:00'
  });

  const handleDataReload = async () => {
    setLoading(true);
    setUploadProgress(0);
    
    try {
      // 模拟进度更新
      const progressInterval = setInterval(() => {
        setUploadProgress(prev => {
          if (prev >= 90) {
            clearInterval(progressInterval);
            return 90;
          }
          return prev + Math.random() * 10;
        });
      }, 500);

      const result = await StockService.reloadData();
      
      clearInterval(progressInterval);
      setUploadProgress(100);
      
      // 更新数据状态
      const mockDataStatus: DataItem[] = [
        {
          stock_code: '000001',
          stock_name: '平安银行',
          status: 'success',
          message: '数据更新成功',
          data_count: 1250,
          last_update: '2024-01-15 14:30:00'
        },
        {
          stock_code: '600000',
          stock_name: '浦发银行',
          status: 'success',
          message: '数据更新成功',
          data_count: 1180,
          last_update: '2024-01-15 14:28:00'
        },
        {
          stock_code: '000002',
          stock_name: '万科A',
          status: 'error',
          message: '数据源连接超时',
          data_count: 0,
          last_update: '2024-01-14 16:00:00'
        }
      ];
      
      setDataStatus(mockDataStatus);
      
    } catch (error) {
      console.error('Data reload failed:', error);
    } finally {
      setLoading(false);
      setTimeout(() => setUploadProgress(0), 2000);
    }
  };

  const uploadProps: UploadProps = {
    name: 'file',
    multiple: true,
    accept: '.csv,.xlsx,.xls',
    customRequest: ({ file, onSuccess, onError }) => {
      // 模拟文件上传
      setTimeout(() => {
        if (Math.random() > 0.1) {
          onSuccess?.({}, file as any);
        } else {
          onError?.(new Error('Upload failed'));
        }
      }, 2000);
    },
    onChange(info) {
      const { status } = info.file;
      if (status === 'done') {
        console.log(`${info.file.name} 文件上传成功`);
      } else if (status === 'error') {
        console.log(`${info.file.name} 文件上传失败`);
      }
    },
  };

  const columns: ColumnsType<DataItem> = [
    {
      title: '股票代码',
      dataIndex: 'stock_code',
      key: 'stock_code',
      width: 120,
      render: (code: string) => <Text strong>{code}</Text>
    },
    {
      title: '股票名称',
      dataIndex: 'stock_name',
      key: 'stock_name',
      width: 150,
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      width: 100,
      render: (status: string) => {
        const config = {
          success: { color: 'success', icon: <CheckCircleOutlined />, text: '成功' },
          error: { color: 'error', icon: <ExclamationCircleOutlined />, text: '失败' },
          processing: { color: 'processing', icon: <ReloadOutlined />, text: '处理中' }
        };
        const { color, icon, text } = config[status as keyof typeof config];
        return <Tag color={color} icon={icon}>{text}</Tag>;
      }
    },
    {
      title: '数据条数',
      dataIndex: 'data_count',
      key: 'data_count',
      width: 100,
      render: (count: number) => <Text>{count.toLocaleString()}</Text>
    },
    {
      title: '最后更新',
      dataIndex: 'last_update',
      key: 'last_update',
      width: 160,
      render: (time: string) => <Text type="secondary">{time}</Text>
    },
    {
      title: '备注',
      dataIndex: 'message',
      key: 'message',
      render: (message: string, record) => (
        <Text type={record.status === 'error' ? 'danger' : 'secondary'}>
          {message}
        </Text>
      )
    },
  ];

  return (
    <div className="data-page">
      {/* 页面标题 */}
      <Card className="data-header">
        <Title level={3}>数据管理</Title>
        <Text type="secondary">
          管理股票数据源，监控数据更新状态，维护数据质量
        </Text>
      </Card>

      {/* 系统统计 */}
      <Card className="system-stats" title="系统概览">
        <Row gutter={24}>
          <Col xs={12} sm={6}>
            <Statistic
              title="股票总数"
              value={systemStats.total_stocks}
              prefix={<DatabaseOutlined />}
            />
          </Col>
          <Col xs={12} sm={6}>
            <Statistic
              title="今日更新"
              value={systemStats.updated_today}
              prefix={<ReloadOutlined />}
            />
          </Col>
          <Col xs={12} sm={6}>
            <Statistic
              title="数据覆盖率"
              value={systemStats.data_coverage}
              suffix="%"
              precision={1}
            />
          </Col>
          <Col xs={12} sm={6}>
            <div className="last-sync-stat">
              <div className="stat-title">最后同步</div>
              <div className="stat-value">{systemStats.last_sync}</div>
            </div>
          </Col>
        </Row>
      </Card>

      {/* 数据操作面板 */}
      <Row gutter={16}>
        <Col xs={24} lg={12}>
          <Card title="数据导入" className="data-import-card">
            <Space direction="vertical" style={{ width: '100%' }}>
              <Alert
                message="支持的文件格式"
                description="CSV、Excel文件，包含股票代码、日期、OHLCV等字段"
                type="info"
                showIcon
                style={{ marginBottom: 16 }}
              />
              
              <Dragger {...uploadProps} className="upload-dragger">
                <p className="ant-upload-drag-icon">
                  <UploadOutlined />
                </p>
                <p className="ant-upload-text">点击或拖拽文件到此区域上传</p>
                <p className="ant-upload-hint">
                  支持单个或批量上传，严格遵循数据格式要求
                </p>
              </Dragger>
            </Space>
          </Card>
        </Col>

        <Col xs={24} lg={12}>
          <Card title="数据同步" className="data-sync-card">
            <Space direction="vertical" style={{ width: '100%' }}>
              <Alert
                message="自动数据更新"
                description="从配置的数据源自动获取最新的股票数据"
                type="success"
                showIcon
                style={{ marginBottom: 16 }}
              />
              
              <div className="sync-controls">
                <Space direction="vertical" style={{ width: '100%' }}>
                  {uploadProgress > 0 && (
                    <Progress 
                      percent={Math.round(uploadProgress)} 
                      status={uploadProgress === 100 ? 'success' : 'active'}
                    />
                  )}
                  
                  <Button
                    type="primary"
                    icon={<ReloadOutlined />}
                    loading={loading}
                    onClick={handleDataReload}
                    size="large"
                    block
                  >
                    {loading ? '同步中...' : '开始同步数据'}
                  </Button>
                </Space>
              </div>
            </Space>
          </Card>
        </Col>
      </Row>

      {/* 数据状态表格 */}
      {dataStatus.length > 0 && (
        <Card title="数据状态" className="data-status-card">
          <Table
            columns={columns}
            dataSource={dataStatus}
            rowKey="stock_code"
            size="small"
            pagination={{
              showSizeChanger: true,
              showQuickJumper: true,
              showTotal: (total, range) => 
                `第 ${range[0]}-${range[1]} 条/共 ${total} 条`,
            }}
          />
        </Card>
      )}

      {/* 帮助信息 */}
      <Card title="数据格式说明" className="help-card">
        <Row gutter={24}>
          <Col xs={24} md={12}>
            <div className="format-section">
              <Title level={5}>CSV文件格式</Title>
              <pre className="format-example">
{`date,stock_code,stock_name,open,high,low,close,volume
2024-01-15,000001,平安银行,12.50,12.80,12.45,12.75,1250000
2024-01-14,000001,平安银行,12.30,12.60,12.25,12.50,1180000`}
              </pre>
            </div>
          </Col>
          <Col xs={24} md={12}>
            <div className="format-section">
              <Title level={5}>字段说明</Title>
              <ul className="field-list">
                <li><strong>date:</strong> 交易日期 (YYYY-MM-DD)</li>
                <li><strong>stock_code:</strong> 6位股票代码</li>
                <li><strong>stock_name:</strong> 股票名称</li>
                <li><strong>open:</strong> 开盘价</li>
                <li><strong>high:</strong> 最高价</li>
                <li><strong>low:</strong> 最低价</li>
                <li><strong>close:</strong> 收盘价</li>
                <li><strong>volume:</strong> 成交量</li>
              </ul>
            </div>
          </Col>
        </Row>
      </Card>
    </div>
  );
};

export default DataPage;