import React, { useState, useEffect } from 'react';
import { Layout, Menu, Button, Typography, Space, Drawer } from 'antd';
import { 
  SearchOutlined, 
  BarChartOutlined, 
  SettingOutlined,
  MenuFoldOutlined,
  MenuUnfoldOutlined,
  HomeOutlined,
  HistoryOutlined,
  DatabaseOutlined
} from '@ant-design/icons';
import { useAppStore } from '@/store';
import { useLocation, useNavigate } from 'react-router-dom';
import './Layout.css';

const { Header, Sider, Content } = Layout;
const { Title } = Typography;

interface AppLayoutProps {
  children: React.ReactNode;
}

const AppLayout: React.FC<AppLayoutProps> = ({ children }) => {
  const navigate = useNavigate();
  const location = useLocation();
  const { sidebarCollapsed, setSidebarCollapsed } = useAppStore();
  const [mobileMenuVisible, setMobileMenuVisible] = useState(false);
  const [isMobile, setIsMobile] = useState(false);

  useEffect(() => {
    const handleResize = () => {
      const mobile = window.innerWidth < 768;
      setIsMobile(mobile);
      if (!mobile) {
        setMobileMenuVisible(false);
      }
    };

    handleResize();
    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, []);

  const menuItems = [
    {
      key: '/',
      icon: <HomeOutlined />,
      label: '首页',
    },
    {
      key: '/query',
      icon: <SearchOutlined />,
      label: '智能选股',
    },
    {
      key: '/chart',
      icon: <BarChartOutlined />,
      label: '图表分析',
    },
    {
      key: '/history',
      icon: <HistoryOutlined />,
      label: '查询历史',
    },
    {
      key: '/data',
      icon: <DatabaseOutlined />,
      label: '数据管理',
    },
    {
      key: '/settings',
      icon: <SettingOutlined />,
      label: '系统设置',
    },
  ];

  const handleMenuClick = ({ key }: { key: string }) => {
    navigate(key);
    if (isMobile) {
      setMobileMenuVisible(false);
    }
  };

  const toggleSidebar = () => {
    if (isMobile) {
      setMobileMenuVisible(!mobileMenuVisible);
    } else {
      setSidebarCollapsed(!sidebarCollapsed);
    }
  };

  const sidebarContent = (
    <Menu
      theme="dark"
      mode="inline"
      selectedKeys={[location.pathname]}
      items={menuItems}
      onClick={handleMenuClick}
      style={{ height: '100%', borderRight: 0 }}
    />
  );

  return (
    <Layout className="app-layout">
      {/* 桌面端侧边栏 */}
      {!isMobile && (
        <Sider 
          trigger={null} 
          collapsible 
          collapsed={sidebarCollapsed}
          theme="dark"
          width={250}
          collapsedWidth={60}
          className="app-sider"
        >
          <div className="app-logo">
            {!sidebarCollapsed ? (
              <Title level={4} style={{ color: 'white', margin: 0 }}>
                智能选股
              </Title>
            ) : (
              <div style={{ color: 'white', fontSize: '18px', fontWeight: 'bold' }}>
                选股
              </div>
            )}
          </div>
          {sidebarContent}
        </Sider>
      )}

      {/* 移动端抽屉式侧边栏 */}
      {isMobile && (
        <Drawer
          title="智能选股系统"
          placement="left"
          onClose={() => setMobileMenuVisible(false)}
          open={mobileMenuVisible}
          bodyStyle={{ padding: 0 }}
          width={250}
        >
          <div style={{ background: '#001529', height: '100%' }}>
            {sidebarContent}
          </div>
        </Drawer>
      )}

      <Layout className="app-main">
        {/* 顶部导航栏 */}
        <Header className="app-header">
          <Space>
            <Button
              type="text"
              icon={sidebarCollapsed || isMobile ? <MenuUnfoldOutlined /> : <MenuFoldOutlined />}
              onClick={toggleSidebar}
              style={{ color: 'white' }}
            />
            
            {!isMobile && (
              <Title level={4} style={{ margin: 0, color: 'white' }}>
                自然语言驱动选股系统
              </Title>
            )}
          </Space>

          <Space>
            <span style={{ color: 'rgba(255, 255, 255, 0.65)' }}>
              {new Date().toLocaleDateString()}
            </span>
          </Space>
        </Header>

        {/* 主要内容区域 */}
        <Content className="app-content">
          <div className="content-wrapper">
            {children}
          </div>
        </Content>
      </Layout>
    </Layout>
  );
};

export default AppLayout;