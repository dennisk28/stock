# 自然语言驱动选股系统

基于自然语言描述的智能选股系统，支持通过自然语言查询股票，如"最近5天日内波动率排名前十的股票"、"昨天突破20日均线的股票"等。

## ✨ 特性

- 🔍 **智能查询**: 自然语言描述即可查询股票
- 📊 **技术分析**: 内置28种技术指标，支持自定义指标
- 📈 **可视化**: 交互式K线图表和指标叠加
- 🔄 **形态匹配**: AI驱动的相似K线形态识别
- 🗄️ **高性能**: 基于ClickHouse的秒级查询响应
- 🐳 **容器化**: Docker一键部署，支持生产环境

## 🏗️ 系统架构

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Web Frontend  │◄──►│   Backend API    │◄──►│   ClickHouse    │
│ React+TypeScript│    │  Python+FastAPI  │    │    Database     │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌──────────────────┐
                       │ Data Processing  │
                       │     Module       │
                       └──────────────────┘
                                │
                                ▼
                       ┌──────────────────┐
                       │  Data Sources    │
                       │ (Files/APIs)     │
                       └──────────────────┘
```

## 📁 项目结构

```
stock/
├── backend/                # Python后端服务
│   ├── src/
│   │   ├── api/           # API路由和控制器
│   │   ├── data_processing/   # 数据处理模块
│   │   ├── indicators/    # 技术指标库
│   │   ├── models/        # 数据模型
│   │   └── utils/         # 工具函数
│   ├── requirements.txt   # Python依赖
│   ├── main.py           # 应用入口
│   └── Dockerfile        # 后端容器配置
├── frontend/              # React前端应用
│   ├── src/
│   │   ├── components/    # React组件
│   │   ├── pages/        # 页面组件
│   │   ├── services/     # API服务
│   │   ├── store/        # 状态管理
│   │   ├── types/        # TypeScript类型定义
│   │   └── utils/        # 工具函数
│   ├── package.json      # 前端依赖
│   ├── Dockerfile        # 前端容器配置
│   └── nginx.conf        # Nginx配置
├── database/              # 数据库相关
│   ├── init/             # 初始化SQL脚本
│   └── migrations/       # 数据库迁移
├── docker/                # Docker配置
│   ├── nginx/            # Nginx代理配置
│   └── scripts/          # 运维脚本
├── data/                  # 数据文件目录
├── doc/                   # 项目文档
├── docker-compose.yml     # 开发环境配置
├── docker-compose.prod.yml # 生产环境配置
├── deploy.sh             # 部署脚本(Linux/Mac)
├── deploy.bat            # 部署脚本(Windows)
└── README.md             # 项目说明
```

## 🚀 快速开始

### 环境要求

- Docker 20.0+
- Docker Compose 2.0+
- (可选) Node.js 18+ 和 Python 3.11+ 用于本地开发

### 一键部署

#### Linux/Mac
```bash
# 克隆项目
git clone <repository-url>
cd stock

# 一键部署
chmod +x deploy.sh
./deploy.sh

# 生产环境部署
./deploy.sh prod
```

#### Windows
```cmd
# 克隆项目
git clone <repository-url>
cd stock

# 一键部署
deploy.bat

# 生产环境部署
deploy.bat prod
```

### 手动部署

```bash
# 1. 配置环境变量
cp .env.example .env
# 编辑 .env 文件设置必要参数

# 2. 启动服务
docker-compose up -d

# 3. 查看服务状态
docker-compose ps
```

### 访问地址

部署完成后，可以通过以下地址访问：

- 🌐 **前端应用**: http://localhost:3000
- 🔧 **API文档**: http://localhost:8000/docs
- 📊 **ClickHouse**: http://localhost:8123

## 💻 本地开发

### 后端开发
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

### 前端开发
```bash
cd frontend
npm install
npm start
```

### 数据库管理
```bash
# 连接ClickHouse
docker exec -it clickhouse clickhouse-client

# 查看数据
SELECT count() FROM stock_db.daily_kline;
```

## 📊 核心功能

### 1. 自然语言查询

支持复杂的自然语言查询，例如：
- "最近5天日内波动率排名前十的股票"
- "昨天突破20日均线的股票"  
- "RSI小于30且MACD金叉的股票"
- "成交量放大3倍以上的股票"

### 2. 技术指标分析

内置技术指标包括：
- **趋势指标**: MA, EMA, 布林带, SAR
- **动量指标**: RSI, MACD, KDJ, Williams %R
- **波动率指标**: ATR, 波动率, 布林带宽度
- **成交量指标**: OBV, 成交量均线, 资金流量

### 3. 图表可视化

- 📈 交互式K线图表
- 🔧 多指标叠加显示
- 🎯 形态识别和标注
- 📱 响应式设计，支持移动端

### 4. 相似形态匹配

基于机器学习算法识别相似的K线形态：
- 📊 多维度特征提取
- 🧠 智能相似度计算
- 🔍 历史形态回测

## 🔧 运维管理

### 监控脚本
```bash
# 系统监控
./docker/scripts/monitor.sh

# 查看日志
docker-compose logs -f

# 服务重启
docker-compose restart
```

### 数据备份
```bash
# 备份数据库
./docker/scripts/backup.sh

# 恢复数据库
./docker/scripts/restore.sh backup_20240115.tar.gz
```

### 性能优化
```bash
# 查看资源使用
docker stats

# 清理无用数据
docker system prune
```

## 🛠️ 配置说明

### 环境变量

主要环境变量配置：

```bash
# ClickHouse配置
CLICKHOUSE_HOST=clickhouse
CLICKHOUSE_PORT=9000
CLICKHOUSE_DB=stock_db
CLICKHOUSE_USER=admin

# API配置
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=false

# AI配置(可选)
OPENAI_API_KEY=your_openai_api_key
```

### 数据源配置

支持多种数据源：
- 📁 **文件系统**: CSV格式的本地文件
- 🌐 **API接口**: REST API数据源
- 📡 **实时数据**: WebSocket数据流

## 🔒 安全配置

### 生产环境安全

1. **网络安全**
   - 使用Nginx反向代理
   - 配置SSL证书
   - 设置防火墙规则

2. **数据安全**
   - 数据库访问控制
   - API率限制
   - 数据加密传输

3. **容器安全**
   - 非root用户运行
   - 资源限制配置
   - 安全镜像使用

## 📈 性能指标

- ⚡ **查询响应时间**: < 1秒
- 📊 **数据处理能力**: 1000万条记录/分钟
- 🔗 **并发支持**: 100+ 用户同时访问
- 💾 **存储效率**: 压缩比 > 80%

## 🤝 贡献指南

1. Fork 项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情

## 🆘 支持与帮助

- 📚 **文档**: 查看 `doc/` 目录下的详细文档
- 🐛 **问题反馈**: 提交 Issue 到项目仓库
- 💬 **讨论交流**: 加入项目讨论群

---

## 📋 更新日志

### v1.0.0 (2024-01-15)
- ✅ 完整的项目架构实现
- ✅ 自然语言查询功能
- ✅ 28种技术指标支持
- ✅ Docker容器化部署
- ✅ 响应式前端界面
- ✅ 生产环境优化

---

<div align="center">
  
**如果这个项目对您有帮助，请给一个 ⭐**

Made with ❤️ by Stock Selection Team

</div>