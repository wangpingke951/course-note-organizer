# 课程笔记自动整理系统

基于 AI 的桌面应用，支持多模态笔记输入（文本、截图、URL、文件、语音），自动分类、语义搜索和 LLM 智能整理。

## 技术栈

**后端：** FastAPI + SQLAlchemy + SQLite + LanceDB + BERT + Sentence-Transformers

**前端：** Electron + React 18 + TypeScript + Ant Design + Tailwind CSS + Zustand

**AI/ML：** BERT-base-chinese（分类）、all-MiniLM-L6-v2（嵌入）、DeepSeek/OpenAI/智谱/讯飞/文心（LLM 整理）

## 功能

- **多模态输入** — 文本、截图 OCR（Tesseract + DeepSeek）、URL 抓取、PDF/DOCX/TXT 解析、语音转文字（Whisper）
- **自动分类** — BERT 零样本分类，7 个类别（学习笔记、算法总结、概念笔记、会议纪要、周报、研究论文、通用）
- **语义搜索** — 向量 + 文本混合搜索（LanceDB）
- **AI 整理** — RAG 上下文 + LLM 流式生成结构化笔记
- **导出** — Markdown / PDF / DOCX
- **同步** — Git / WebDAV

## 快速开始

### 后端

```bash
cd backend
pip install -r requirements.txt
cp .env.example .env   # 编辑 .env 填入 API Key
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

API 文档：http://localhost:8000/docs

### 前端

```bash
cd frontend
npm install
npm run dev              # 浏览器开发模式 (端口 5173)
npm run electron-dev     # Electron 桌面应用模式
```

### 测试

```bash
cd backend
pytest tests/ -v --cov=. --cov-report=term-missing
```

## 模型下载

需要手动下载模型文件到项目根目录：

- [bert-base-chinese](https://huggingface.co/google-bert/bert-base-chinese) — 文本分类
- [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) — 向量嵌入

在 `backend/.env` 中配置模型路径：

```env
EMBEDDING_MODEL_PATH=C:/path/to/all-MiniLM-L6-v2
BERT_MODEL_PATH=C:/path/to/bert-base-chinese
```

## 项目结构

```
├── backend/
│   ├── main.py              # FastAPI 入口，路由注册
│   ├── core/                # 配置、安全、异常处理
│   ├── api/v1/              # API 路由（auth, records, notes, ai, search, parse...）
│   ├── services/            # 业务逻辑层（ai, classification, embedding, parse...）
│   ├── repositories/        # 数据访问层
│   ├── database/            # SQLAlchemy 模型和会话
│   ├── vector_db/           # LanceDB 向量数据库
│   └── tests/               # pytest 测试
├── frontend/
│   ├── src/
│   │   ├── pages/           # 页面组件（Home, Records, Notes, AIOrganize...）
│   │   ├── components/      # 共享组件（Layout, MarkdownEditor...）
│   │   ├── services/api.ts  # Axios API 封装
│   │   ├── stores/          # Zustand 状态管理
│   │   └── types/           # TypeScript 类型定义
│   └── public/              # Electron 主进程和预加载
└── .github/workflows/       # CI (flake8 + pytest)
```
