import React, { useRef, useEffect, useState } from 'react';
import ReactECharts from 'echarts-for-react';
import { Card, Select, Space, Button, Tooltip } from 'antd';
import { FullscreenOutlined, DownloadOutlined, SettingOutlined } from '@ant-design/icons';
import { useChartStore } from '@/store';
import { INDICATOR_CONFIG, CHART_COLORS, TIME_RANGE_OPTIONS } from '@/utils';
import type { KlineData } from '@/types';
import './StockChart.css';

const { Option } = Select;

interface StockChartProps {
  data: KlineData[];
  stockCode?: string;
  stockName?: string;
  height?: number;
  loading?: boolean;
}

const StockChart: React.FC<StockChartProps> = ({
  data,
  stockCode,
  stockName,
  height = 400,
  loading = false
}) => {
  const chartRef = useRef<any>();
  const [chartOptions, setChartOptions] = useState<any>({});
  const { selectedIndicators, timeRange, chartType, setSelectedIndicators, setTimeRange, setChartType } = useChartStore();

  useEffect(() => {
    if (data.length === 0) return;

    const option = generateChartOption();
    setChartOptions(option);
  }, [data, selectedIndicators, chartType]);

  const generateChartOption = () => {
    // 准备K线数据
    const klineData = data.map(item => [
      item.open,
      item.close,
      item.low,
      item.high
    ]);

    const volumes = data.map(item => item.volume);
    const dates = data.map(item => item.date);

    // 基础配置
    const option: any = {
      animation: false,
      backgroundColor: '#ffffff',
      grid: [
        {
          left: '10%',
          right: '8%',
          height: '50%',
          top: '10%'
        },
        {
          left: '10%',
          right: '8%',
          top: '70%',
          height: '16%'
        }
      ],
      xAxis: [
        {
          type: 'category',
          data: dates,
          boundaryGap: false,
          axisLine: { onZero: false },
          splitLine: { show: false },
          min: 'dataMin',
          max: 'dataMax',
          axisLabel: {
            formatter: (value: string) => {
              return new Date(value).toLocaleDateString();
            }
          }
        },
        {
          type: 'category',
          gridIndex: 1,
          data: dates,
          boundaryGap: false,
          axisLine: { onZero: false },
          axisTick: { show: false },
          splitLine: { show: false },
          axisLabel: { show: false },
          min: 'dataMin',
          max: 'dataMax'
        }
      ],
      yAxis: [
        {
          scale: true,
          splitArea: {
            show: true
          }
        },
        {
          scale: true,
          gridIndex: 1,
          splitNumber: 2,
          axisLabel: { show: false },
          axisLine: { show: false },
          axisTick: { show: false },
          splitLine: { show: false }
        }
      ],
      dataZoom: [
        {
          type: 'inside',
          xAxisIndex: [0, 1],
          start: 70,
          end: 100
        },
        {
          show: true,
          xAxisIndex: [0, 1],
          type: 'slider',
          bottom: '1%',
          start: 70,
          end: 100
        }
      ],
      tooltip: {
        trigger: 'axis',
        axisPointer: {
          type: 'cross'
        },
        formatter: (params: any) => {
          const data = params[0];
          if (!data) return '';
          
          const date = data.axisValue;
          const kline = data.data || [];
          const [open, close, low, high] = kline;
          
          let html = `<div style="padding: 8px;">`;
          html += `<div style="font-weight: bold; margin-bottom: 4px;">${date}</div>`;
          html += `<div>开盘：${open?.toFixed(2) || '--'}</div>`;
          html += `<div>收盘：${close?.toFixed(2) || '--'}</div>`;
          html += `<div>最高：${high?.toFixed(2) || '--'}</div>`;
          html += `<div>最低：${low?.toFixed(2) || '--'}</div>`;
          
          // 显示成交量
          const volumeParam = params.find((p: any) => p.seriesName === '成交量');
          if (volumeParam) {
            html += `<div>成交量：${volumeParam.data?.toLocaleString() || '--'}</div>`;
          }
          
          html += `</div>`;
          return html;
        }
      },
      legend: {
        data: ['K线', '成交量', ...selectedIndicators.map(ind => INDICATOR_CONFIG[ind as keyof typeof INDICATOR_CONFIG]?.name || ind)]
      },
      series: []
    };

    // 添加K线图
    if (chartType === 'kline') {
      option.series.push({
        name: 'K线',
        type: 'candlestick',
        data: klineData,
        itemStyle: {
          color: CHART_COLORS.up,
          color0: CHART_COLORS.down,
          borderColor: CHART_COLORS.up,
          borderColor0: CHART_COLORS.down
        },
        markPoint: {
          label: {
            formatter: (param: any) => param.value != null ? Math.round(param.value) + '' : ''
          },
          data: [
            {
              name: 'Mark',
              coord: ['2013/5/31', 2300],
              value: 2300,
              itemStyle: {
                color: 'rgb(41,60,85)'
              }
            }
          ],
          tooltip: {
            formatter: (param: any) => param.name + '<br>' + (param.data.coord || '')
          }
        }
      });
    } else {
      // 线型图
      const lineData = data.map(item => item.close);
      option.series.push({
        name: '收盘价',
        type: 'line',
        data: lineData,
        smooth: true,
        lineStyle: {
          color: CHART_COLORS.neutral,
          width: 2
        },
        areaStyle: {
          opacity: 0.1
        }
      });
    }

    // 添加成交量
    option.series.push({
      name: '成交量',
      type: 'bar',
      xAxisIndex: 1,
      yAxisIndex: 1,
      data: volumes,
      itemStyle: {
        color: CHART_COLORS.volume,
        opacity: 0.7
      }
    });

    // 添加技术指标
    selectedIndicators.forEach(indicator => {
      if (data[0] && data[0].hasOwnProperty(indicator)) {
        const indicatorData = data.map(item => (item as any)[indicator]).filter(v => v != null);
        const config = INDICATOR_CONFIG[indicator as keyof typeof INDICATOR_CONFIG];
        
        if (indicatorData.length > 0 && config) {
          option.series.push({
            name: config.name,
            type: 'line',
            data: data.map(item => (item as any)[indicator]),
            smooth: true,
            lineStyle: {
              color: config.color,
              width: 1.5
            },
            symbol: 'none'
          });
        }
      }
    });

    return option;
  };

  const handleIndicatorChange = (indicators: string[]) => {
    setSelectedIndicators(indicators);
  };

  const handleTimeRangeChange = (range: string) => {
    setTimeRange(range as any);
  };

  const handleChartTypeChange = (type: 'kline' | 'line') => {
    setChartType(type);
  };

  const handleFullscreen = () => {
    if (chartRef.current) {
      const chartInstance = chartRef.current.getEchartsInstance();
      // 这里可以实现全屏功能
    }
  };

  const handleDownload = () => {
    if (chartRef.current) {
      const chartInstance = chartRef.current.getEchartsInstance();
      const url = chartInstance.getDataURL({
        pixelRatio: 2,
        backgroundColor: '#fff'
      });
      
      const link = document.createElement('a');
      link.download = `${stockCode || 'chart'}_${new Date().toISOString().slice(0, 10)}.png`;
      link.href = url;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
    }
  };

  return (
    <Card 
      className="stock-chart"
      size="small"
      title={
        <Space>
          <span>{stockName || stockCode || '股票图表'}</span>
          {stockCode && (
            <span style={{ fontSize: '12px', color: '#666' }}>
              ({stockCode})
            </span>
          )}
        </Space>
      }
      extra={
        <Space>
          <Select
            value={chartType}
            onChange={handleChartTypeChange}
            size="small"
            style={{ width: 80 }}
          >
            <Option value="kline">K线</Option>
            <Option value="line">线图</Option>
          </Select>
          
          <Select
            value={timeRange}
            onChange={handleTimeRangeChange}
            size="small"
            style={{ width: 80 }}
          >
            {TIME_RANGE_OPTIONS.map(option => (
              <Option key={option.value} value={option.value}>
                {option.label}
              </Option>
            ))}
          </Select>

          <Select
            mode="multiple"
            value={selectedIndicators}
            onChange={handleIndicatorChange}
            placeholder="选择指标"
            size="small"
            style={{ width: 120 }}
            maxTagCount={2}
          >
            {Object.entries(INDICATOR_CONFIG).map(([key, config]) => (
              <Option key={key} value={key}>
                {config.name}
              </Option>
            ))}
          </Select>

          <Tooltip title="全屏">
            <Button 
              icon={<FullscreenOutlined />} 
              size="small" 
              onClick={handleFullscreen}
            />
          </Tooltip>
          
          <Tooltip title="下载图片">
            <Button 
              icon={<DownloadOutlined />} 
              size="small" 
              onClick={handleDownload}
            />
          </Tooltip>
        </Space>
      }
    >
      <div className="chart-container">
        <ReactECharts
          ref={chartRef}
          option={chartOptions}
          style={{ height }}
          opts={{ renderer: 'canvas' }}
          showLoading={loading}
          theme="light"
        />
      </div>
    </Card>
  );
};

export default StockChart;