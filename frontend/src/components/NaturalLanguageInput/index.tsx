import React, { useState } from 'react';
import { Input, Button, Space, Card, Tooltip, Tag } from 'antd';
import { SearchOutlined, HistoryOutlined, QuestionCircleOutlined } from '@ant-design/icons';
import { QUERY_EXAMPLES } from '@/utils';
import { useQueryStore, useAppStore } from '@/store';
import type { QueryHistory } from '@/types';
import { generateId } from '@/utils';
import './NaturalLanguageInput.css';

const { TextArea } = Input;

interface NaturalLanguageInputProps {
  onQuery: (query: string) => void;
  loading?: boolean;
}

const NaturalLanguageInput: React.FC<NaturalLanguageInputProps> = ({
  onQuery,
  loading = false
}) => {
  const [inputValue, setInputValue] = useState('');
  const { queryHistory, addQueryHistory } = useAppStore();
  const { isQuerying } = useQueryStore();

  const handleQuery = () => {
    if (!inputValue.trim() || isQuerying) return;

    // 添加到查询历史
    const historyItem: QueryHistory = {
      id: generateId(),
      query: inputValue.trim(),
      timestamp: new Date().toISOString(),
      result_count: 0,
      execution_time: 0,
    };
    addQueryHistory(historyItem);

    // 执行查询
    onQuery(inputValue.trim());
  };

  const handleExampleClick = (example: string) => {
    setInputValue(example);
  };

  const handleHistoryClick = (query: string) => {
    setInputValue(query);
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) {
      handleQuery();
    }
  };

  return (
    <Card className="natural-language-input" size="small">
      <div className="input-section">
        <div className="input-header">
          <Space>
            <SearchOutlined />
            <span>自然语言查询</span>
            <Tooltip title="支持中文查询，如：最近5天波动率排名前10的股票">
              <QuestionCircleOutlined style={{ color: '#1890ff' }} />
            </Tooltip>
          </Space>
        </div>
        
        <TextArea
          value={inputValue}
          onChange={(e) => setInputValue(e.target.value)}
          onKeyDown={handleKeyPress}
          placeholder="请输入查询条件，例如：最近5天波动率排名前10的股票"
          autoSize={{ minRows: 2, maxRows: 4 }}
          className="query-input"
        />
        
        <div className="input-actions">
          <Button
            type="primary"
            icon={<SearchOutlined />}
            onClick={handleQuery}
            loading={loading || isQuerying}
            disabled={!inputValue.trim()}
            size="large"
          >
            {isQuerying ? '查询中...' : '查询股票'}
          </Button>
          <span className="tip">Ctrl+Enter 快速查询</span>
        </div>
      </div>

      {/* 查询示例 */}
      <div className="examples-section">
        <div className="section-title">查询示例：</div>
        <div className="examples-list">
          {QUERY_EXAMPLES.map((example, index) => (
            <Tag
              key={index}
              className="example-tag"
              onClick={() => handleExampleClick(example)}
            >
              {example}
            </Tag>
          ))}
        </div>
      </div>

      {/* 查询历史 */}
      {queryHistory.length > 0 && (
        <div className="history-section">
          <div className="section-title">
            <HistoryOutlined /> 查询历史：
          </div>
          <div className="history-list">
            {queryHistory.slice(0, 5).map((item) => (
              <Tag
                key={item.id}
                className="history-tag"
                onClick={() => handleHistoryClick(item.query)}
              >
                {item.query}
              </Tag>
            ))}
          </div>
        </div>
      )}
    </Card>
  );
};

export default NaturalLanguageInput;