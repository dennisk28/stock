import React, { useState } from 'react';
import { Card, Form, Input, Switch, Button, Divider, Typography, Space, Select, InputNumber, Row, Col, message } from 'antd';
import { SaveOutlined, ReloadOutlined, SettingOutlined } from '@ant-design/icons';
import { useAppStore } from '@/store';
import type { UserPreferences } from '@/types';
import './SettingsPage.css';

const { Title, Text } = Typography;
const { Option } = Select;

const SettingsPage: React.FC = () => {
  const { userPreferences, setUserPreferences } = useAppStore();
  const [form] = Form.useForm();
  const [saving, setSaving] = useState(false);

  const handleSave = async (values: any) => {
    setSaving(true);
    try {
      // 模拟保存延迟
      await new Promise(resolve => setTimeout(resolve, 1000));
      
      const newPreferences: Partial<UserPreferences> = {
        default_indicators: values.default_indicators,
        chart_theme: values.chart_theme,
        auto_refresh: values.auto_refresh,
        refresh_interval: values.refresh_interval * 1000, // 转换为毫秒
      };
      
      setUserPreferences(newPreferences);
      message.success('设置保存成功');
    } catch (error) {
      message.error('设置保存失败');
    } finally {
      setSaving(false);
    }
  };

  const handleReset = () => {
    form.setFieldsValue({
      default_indicators: userPreferences.default_indicators,
      chart_theme: userPreferences.chart_theme,
      auto_refresh: userPreferences.auto_refresh,
      refresh_interval: userPreferences.refresh_interval / 1000, // 转换为秒
    });
    message.info('已重置为当前保存的设置');
  };

  const initialValues = {
    default_indicators: userPreferences.default_indicators,
    chart_theme: userPreferences.chart_theme,
    auto_refresh: userPreferences.auto_refresh,
    refresh_interval: userPreferences.refresh_interval / 1000,
  };

  return (
    <div className="settings-page">
      <Card className="settings-header">
        <Title level={3}>
          <SettingOutlined /> 系统设置
        </Title>
        <Text type="secondary">
          配置您的个人偏好设置，优化使用体验
        </Text>
      </Card>

      <Row gutter={24}>
        <Col xs={24} lg={16}>
          <Card title="用户偏好设置" className="settings-form-card">
            <Form
              form={form}
              layout="vertical"
              initialValues={initialValues}
              onFinish={handleSave}
              className="settings-form"
            >
              <Title level={5}>显示设置</Title>
              
              <Form.Item
                label="默认技术指标"
                name="default_indicators"
                help="在图表中默认显示的技术指标"
              >
                <Select
                  mode="multiple"
                  placeholder="选择默认显示的技术指标"
                  style={{ width: '100%' }}
                >
                  <Option value="ma5">MA5 (5日均线)</Option>
                  <Option value="ma10">MA10 (10日均线)</Option>
                  <Option value="ma20">MA20 (20日均线)</Option>
                  <Option value="ma60">MA60 (60日均线)</Option>
                  <Option value="rsi">RSI (相对强弱指数)</Option>
                  <Option value="macd">MACD</Option>
                  <Option value="kdj">KDJ</Option>
                  <Option value="volume">成交量</Option>
                  <Option value="obv">OBV (能量潮)</Option>
                  <Option value="atr">ATR (真实波动)</Option>
                </Select>
              </Form.Item>

              <Form.Item
                label="图表主题"
                name="chart_theme"
                help="选择图表的配色主题"
              >
                <Select>
                  <Option value="light">浅色主题</Option>
                  <Option value="dark">深色主题</Option>
                </Select>
              </Form.Item>

              <Divider />

              <Title level={5}>数据更新设置</Title>

              <Form.Item
                label="自动刷新"
                name="auto_refresh"
                valuePropName="checked"
                help="是否自动刷新数据"
              >
                <Switch />
              </Form.Item>

              <Form.Item
                label="刷新间隔 (秒)"
                name="refresh_interval"
                help="自动刷新的时间间隔，单位秒"
              >
                <InputNumber
                  min={10}
                  max={300}
                  step={10}
                  style={{ width: 120 }}
                />
              </Form.Item>

              <Divider />

              <Form.Item>
                <Space>
                  <Button
                    type="primary"
                    htmlType="submit"
                    icon={<SaveOutlined />}
                    loading={saving}
                  >
                    保存设置
                  </Button>
                  <Button
                    icon={<ReloadOutlined />}
                    onClick={handleReset}
                  >
                    重置
                  </Button>
                </Space>
              </Form.Item>
            </Form>
          </Card>
        </Col>

        <Col xs={24} lg={8}>
          <Card title="系统信息" className="system-info-card">
            <div className="info-list">
              <div className="info-item">
                <span className="info-label">系统版本：</span>
                <span className="info-value">v1.0.0</span>
              </div>
              <div className="info-item">
                <span className="info-label">构建时间：</span>
                <span className="info-value">2024-01-15</span>
              </div>
              <div className="info-item">
                <span className="info-label">数据库：</span>
                <span className="info-value">ClickHouse</span>
              </div>
              <div className="info-item">
                <span className="info-label">后端：</span>
                <span className="info-value">Python FastAPI</span>
              </div>
              <div className="info-item">
                <span className="info-label">前端：</span>
                <span className="info-value">React + TypeScript</span>
              </div>
            </div>
          </Card>

          <Card title="使用统计" className="usage-stats-card">
            <div className="stats-list">
              <div className="stat-item">
                <div className="stat-value">156</div>
                <div className="stat-label">今日查询次数</div>
              </div>
              <div className="stat-item">
                <div className="stat-value">1,234</div>
                <div className="stat-label">总查询次数</div>
              </div>
              <div className="stat-item">
                <div className="stat-value">98.5%</div>
                <div className="stat-label">查询成功率</div>
              </div>
              <div className="stat-item">
                <div className="stat-value">850ms</div>
                <div className="stat-label">平均响应时间</div>
              </div>
            </div>
          </Card>

          <Card title="帮助与支持" className="help-card">
            <div className="help-content">
              <div className="help-item">
                <Text strong>快捷键：</Text>
                <ul>
                  <li>Ctrl+Enter：快速查询</li>
                  <li>Ctrl+R：刷新页面</li>
                  <li>F11：全屏切换</li>
                </ul>
              </div>
              <div className="help-item">
                <Text strong>技术支持：</Text>
                <p>
                  <Text type="secondary">
                    如有问题请联系技术支持团队
                  </Text>
                </p>
              </div>
            </div>
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default SettingsPage;