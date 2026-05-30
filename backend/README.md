# 课程笔记自动整理系统后端

基于文本分类的课程笔记自动整理系统后端API服务。

## 功能特性

- **多模态记录捕获**: 支持截图OCR、URL解析、文件解析、语音转录
- **智能笔记整理**: 基于RAG和LLM的智能整理，支持自定义模板
- **向量检索**: 基于语义相似度的碎片记录检索
- **多格式导出**: 支持Markdown、PDF、Docx等格式导出
- **数据同步**: 支持Git和WebDAV同步
- **本地优先**: 所有数据本地存储，保护用户隐私

## 技术栈

- **后端框架**: FastAPI + Python 3.10+
- **数据库**: SQLite (本地存储) + LanceDB (向量数据库)
- **AI模型**: 
  - 文本分类: BERT-base-chinese
  - 文本嵌入: all-MiniLM-L6-v2
  - 大语言模型: 支持OpenAI、智谱AI、讯飞星火、百度文心、DeepSeek等
- **开发工具**: Black、Flake8、MyPy、Pytest

## 项目结构

```
backend/
├── api/                      # API接口层
├── services/                # 业务逻辑层
├── repositories/            # 数据访问层
├── models/                 # AI模型层
├── database/               # 数据库层
├── vector_db/              # 向量数据库层
├── core/                   # 核心配置层
├── utils/                  # 工具函数层
├── tests/                  # 测试层
├── data/                   # 数据目录
├── docs/                   # 文档目录
├── scripts/                # 脚本目录
├── main.py                # 应用入口
├── requirements.txt       # 依赖包清单
└── README.md             # 项目说明
```

## 快速开始

### 1. 环境准备

```bash
# 克隆项目
git clone <repository-url>
cd backend

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置环境变量

复制环境变量模板并配置：

```bash
cp .env.example .env
```

编辑`.env`文件，配置API密钥和其他设置。

### 3. 初始化数据库

```bash
python -c "from database.session import init_db; init_db()"
```

### 4. 启动服务

```bash
# 开发模式（热重载）
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# 生产模式
uvicorn main:app --host 0.0.0.0 --port 8000
```

### 5. 访问API文档

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API接口

### 核心API端点

| 端点 | 方法 | 描述 |
|------|------|------|
| `/api/v1/records` | GET/POST | 记录管理 |
| `/api/v1/notes` | GET/POST | 笔记管理 |
| `/api/v1/parse/*` | POST | 解析服务 |
| `/api/v1/embedding` | POST | 文本嵌入 |
| `/api/v1/search` | POST | 向量检索 |
| `/api/v1/organize` | POST | 智能整理 |
| `/api/v1/export` | POST | 笔记导出 |
| `/api/v1/sync/*` | POST | 数据同步 |
| `/health` | GET | 健康检查 |

### 认证

API使用Bearer Token认证。在请求头中添加：

```
Authorization: Bearer <your-token>
```

## 开发指南

### 代码规范

```bash
# 代码格式化
black .

# 代码检查
flake8 .

# 类型检查
mypy .
```

### 测试

```bash
# 运行所有测试
pytest

# 运行特定测试
pytest tests/unit/

# 生成测试覆盖率报告
pytest --cov=.
```

### 数据库迁移

使用Alembic进行数据库迁移：

```bash
# 生成迁移脚本
alembic revision --autogenerate -m "描述"

# 应用迁移
alembic upgrade head

# 回滚迁移
alembic downgrade -1
```

## 部署

### Docker部署

```bash
# 构建镜像
docker build -t note-sort-backend .

# 运行容器
docker run -p 8000:8000 --env-file .env note-sort-backend
```

### Docker Compose

```bash
docker-compose up -d
```

## 配置说明

### 环境变量

关键环境变量配置：

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `DATABASE_URL` | 数据库连接字符串 | `sqlite:///./data/database/note_sort.db` |
| `LANCEDB_URI` | 向量数据库路径 | `./data/vector_db` |
| `SECRET_KEY` | JWT密钥 | `your-secret-key` |
| `OPENAI_API_KEY` | OpenAI API密钥 | - |
| `DEEPSEEK_API_KEY` | DeepSeek API密钥 | - |
| `LOG_LEVEL` | 日志级别 | `INFO` |

### AI模型配置

系统支持多种AI模型，可根据需要配置：

1. **本地模型**: BERT-base-chinese、all-MiniLM-L6-v2
2. **云端大模型**: OpenAI GPT、智谱AI、讯飞星火、百度文心、DeepSeek

## 贡献指南

1. Fork项目
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送分支 (`git push origin feature/AmazingFeature`)
5. 创建Pull Request

## 许可证

本项目采用MIT许可证。详见LICENSE文件。

## 联系方式

- 项目仓库: [GitHub Repository]
- 问题反馈: [Issues]
- 邮箱: backend-team@example.com