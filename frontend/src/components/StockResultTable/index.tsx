import React, { useMemo } from 'react';
import { Table, Tag, Typography, Space, Tooltip } from 'antd';
import type { ColumnsType } from 'antd/es/table';
import { TrendingUpOutlined, TrendingDownOutlined, MinusOutlined } from '@ant-design/icons';
import { formatNumber, getTrendColor, formatStockCode } from '@/utils';
import type { StockQueryResult } from '@/types';
import './StockResultTable.css';

const { Text } = Typography;

interface StockResultTableProps {
  data: StockQueryResult[];
  loading?: boolean;
  onStockClick?: (stock: StockQueryResult) => void;
}

const StockResultTable: React.FC<StockResultTableProps> = ({
  data,
  loading = false,
  onStockClick
}) => {
  const columns: ColumnsType<StockQueryResult> = useMemo(() => [
    {
      title: '股票代码',
      dataIndex: 'stock_code',
      key: 'stock_code',
      width: 120,
      render: (code: string) => (
        <Text strong style={{ color: '#1890ff' }}>
          {formatStockCode(code)}
        </Text>
      ),
    },
    {
      title: '股票名称',
      dataIndex: 'stock_name',
      key: 'stock_name',
      width: 150,
      render: (name: string) => (
        <Text>{name || '--'}</Text>
      ),
    },
    {
      title: '日期',
      dataIndex: 'date',
      key: 'date',
      width: 100,
      render: (date: string) => (
        <Text type="secondary">{date}</Text>
      ),
    },
    {
      title: '收盘价',
      key: 'close',
      width: 100,
      render: (_, record) => {
        const close = record.indicators.close;
        return (
          <Text strong style={{ fontSize: '14px' }}>
            {formatNumber(close, { decimals: 2 })}
          </Text>
        );
      },
    },
    {
      title: '涨跌幅',
      key: 'change_rate',
      width: 100,
      render: (_, record) => {
        const changeRate = record.indicators.daily_return || 0;
        const color = getTrendColor(changeRate);
        const icon = changeRate > 0 ? <TrendingUpOutlined /> : 
                    changeRate < 0 ? <TrendingDownOutlined /> : 
                    <MinusOutlined />;
        
        return (
          <Space>
            <Text style={{ color, fontWeight: 'bold' }}>
              {formatNumber(changeRate, { decimals: 2, showSign: true, percentage: true })}
            </Text>
            <span style={{ color }}>{icon}</span>
          </Space>
        );
      },
    },
    {
      title: '成交量',
      key: 'volume',
      width: 120,
      render: (_, record) => {
        const volume = record.indicators.volume;
        return (
          <Text>{formatNumber(volume, { decimals: 0 })}</Text>
        );
      },
    },
    {
      title: 'RSI',
      key: 'rsi',
      width: 80,
      render: (_, record) => {
        const rsi = record.indicators.rsi;
        if (!rsi) return <Text type="secondary">--</Text>;
        
        const color = rsi > 70 ? '#f5222d' : rsi < 30 ? '#52c41a' : '#666';
        return (
          <Tooltip title={`RSI: ${formatNumber(rsi, { decimals: 1 })}`}>
            <Tag color={rsi > 70 ? 'red' : rsi < 30 ? 'green' : 'default'}>
              {formatNumber(rsi, { decimals: 1 })}
            </Tag>
          </Tooltip>
        );
      },
    },
    {
      title: 'MACD',
      key: 'macd',
      width: 80,
      render: (_, record) => {
        const macd = record.indicators.macd;
        if (!macd) return <Text type="secondary">--</Text>;
        
        const color = macd > 0 ? '#f5222d' : '#52c41a';
        return (
          <Text style={{ color, fontSize: '12px' }}>
            {formatNumber(macd, { decimals: 3 })}
          </Text>
        );
      },
    },
    {
      title: 'MA20偏离',
      key: 'ma20_deviation',
      width: 100,
      render: (_, record) => {
        const close = record.indicators.close;
        const ma20 = record.indicators.ma20;
        
        if (!close || !ma20) return <Text type="secondary">--</Text>;
        
        const deviation = ((close - ma20) / ma20) * 100;
        const color = getTrendColor(deviation);
        
        return (
          <Text style={{ color, fontSize: '12px' }}>
            {formatNumber(deviation, { decimals: 2, showSign: true })}%
          </Text>
        );
      },
    },
    {
      title: '波动率',
      key: 'volatility',
      width: 100,
      render: (_, record) => {
        const volatility = record.indicators.volatility;
        if (!volatility) return <Text type="secondary">--</Text>;
        
        return (
          <Text style={{ fontSize: '12px' }}>
            {formatNumber(volatility * 100, { decimals: 2 })}%
          </Text>
        );
      },
    },
  ], []);

  return (
    <div className="stock-result-table">
      <Table
        columns={columns}
        dataSource={data}
        loading={loading}
        rowKey={(record) => `${record.stock_code}_${record.date}`}
        size="small"
        scroll={{ x: true }}
        pagination={{
          showSizeChanger: true,
          showQuickJumper: true,
          showTotal: (total, range) => 
            `第 ${range[0]}-${range[1]} 条/共 ${total} 条`,
          pageSizeOptions: ['20', '50', '100'],
          defaultPageSize: 20,
        }}
        onRow={(record) => ({
          onClick: () => onStockClick?.(record),
          style: { cursor: 'pointer' },
        })}
        className="result-table"
      />
    </div>
  );
};

export default StockResultTable;