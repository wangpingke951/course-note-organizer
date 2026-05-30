# 课程笔记自动整理系统 - 前端

基于 Electron + React + TypeScript 的桌面应用程序，提供课程笔记自动整理系统的用户界面。

## 技术栈

- **框架**: Electron + React 18 + TypeScript
- **构建工具**: Vite
- **UI组件库**: Ant Design 5.x
- **状态管理**: Zustand
- **路由**: React Router 6
- **样式**: Tailwind CSS + Ant Design
- **HTTP客户端**: Axios
- **包管理**: npm

## 项目结构

```
frontend/
├── public/                 # 静态资源
│   ├── electron.js         # Electron主进程
│   ├── preload.js          # Electron预加载脚本
│   └── index.html          # HTML模板
├── src/                    # 源代码
│   ├── components/         # 公共组件
│   │   └── Layout/         # 布局组件
│   ├── pages/             # 页面组件
│   │   ├── Home/          # 首页
│   │   ├── Records/       # 记录管理
│   │   ├── Notes/         # 笔记管理
│   │   ├── AIOrganize/    # AI智能组织
│   │   └── Settings/      # 系统设置
│   ├── services/          # API服务
│   ├── stores/            # 状态管理
│   ├── types/             # TypeScript类型定义
│   ├── utils/             # 工具函数
│   ├── App.tsx            # 应用根组件
│   ├── main.tsx           # 应用入口
│   └── index.css          # 全局样式
├── package.json           # 项目配置
├── vite.config.ts         # Vite配置
├── tailwind.config.js     # Tailwind配置
├── tsconfig.json          # TypeScript配置
└── README.md              # 项目说明
```

## 功能特性

### 核心功能
- 📝 **记录管理**: 支持多模态输入（文本、URL、图片、文件、音频）
- 📚 **笔记管理**: 查看、编辑、导出已整理的笔记
- 🤖 **AI智能组织**: 基于AI技术自动整理和分类笔记
- ⚙️ **系统设置**: 个性化配置和API密钥管理

### 用户界面特性
- 🎨 **现代化设计**: 基于Ant Design的现代化UI设计
- 🌙 **深色模式**: 支持深色/浅色主题切换
- 📱 **响应式布局**: 适配不同屏幕尺寸
- 🔔 **通知系统**: 实时操作反馈和系统通知
- ⚡ **快速响应**: 优化的性能和用户体验

### 技术特性
- 🔧 **TypeScript**: 完整的类型安全支持
- 🛠️ **热重载**: 开发环境下的快速迭代
- 📦 **模块化**: 清晰的代码组织和模块划分
- 🔒 **安全性**: Electron安全最佳实践
- 📊 **状态管理**: 统一的状态管理方案

## 安装和运行

### 环境要求

- Node.js 16.0 或更高版本
- npm 7.0 或更高版本

### 安装依赖

```bash
# 进入前端目录
cd frontend

# 安装依赖
npm install
```

### 开发模式运行

```bash
# 启动开发服务器和Electron应用
npm run electron-dev
```

这将同时启动：
- Vite开发服务器（端口5173）
- Electron应用窗口

### 构建生产版本

```bash
# 构建React应用
npm run build

# 构建Electron应用
npm run build-electron
```

### 其他脚本

```bash
# 仅启动开发服务器
npm run dev

# 仅启动Electron应用
npm run electron

# 代码检查
npm run lint

# 类型检查
npm run typecheck

# 预览构建结果
npm run preview
```

## 开发指南

### 添加新页面

1. 在 `src/pages/` 目录下创建新的页面组件
2. 在 `src/App.tsx` 中添加路由配置
3. 在 `src/components/Layout/` 中添加菜单项（如果需要）

### 添加新API服务

1. 在 `src/services/` 目录下创建新的服务文件
2. 使用 `apiService` 进行HTTP请求
3. 在 `src/types/` 中定义相关类型

### 状态管理

使用 Zustand 进行状态管理：

```typescript
import { create } from 'zustand'

interface AppState {
  // 状态定义
  darkMode: boolean
  // 操作方法
  setDarkMode: (darkMode: boolean) => void
}

export const useAppStore = create<AppState>((set) => ({
  darkMode: false,
  setDarkMode: (darkMode) => set({ darkMode }),
}))
```

### 样式开发

- 使用 Tailwind CSS 进行样式开发
- 组件样式优先使用 Ant Design 组件
- 自定义样式在 `src/index.css` 中定义

## 与后端API集成

前端通过 RESTful API 与后端服务通信：

### API基础配置

```typescript
// 基础URL
baseURL: 'http://localhost:8000/api/v1'

// 认证头
Authorization: 'Bearer {token}'
```

### 主要API端点

- `GET /records` - 获取记录列表
- `POST /records` - 创建新记录
- `GET /records/{id}` - 获取记录详情
- `PUT /records/{id}` - 更新记录
- `DELETE /records/{id}` - 删除记录

- `GET /notes` - 获取笔记列表
- `POST /notes` - 创建新笔记
- `GET /notes/{id}` - 获取笔记详情
- `PUT /notes/{id}` - 更新笔记
- `DELETE /notes/{id}` - 删除笔记

- `POST /ai/organize` - AI智能组织
- `POST /parse` - 内容解析
- `POST /embedding` - 向量嵌入

## 部署说明

### 开发环境部署

1. 确保后端服务运行在 `http://localhost:8000`
2. 运行 `npm run electron-dev`
3. 应用将自动打开Electron窗口

### 生产环境部署

1. 构建应用：`npm run build-electron`
2. 构建产物位于 `dist-electron/` 目录
3. 打包分发对应的平台安装包

### 环境变量配置

创建 `.env` 文件配置环境变量：

```env
# API基础地址
VITE_API_BASE_URL=http://localhost:8000/api/v1

# 开发模式
VITE_DEV=true

# Electron配置
VITE_ELECTRON_DEV_TOOLS=true
```

## 常见问题

### 端口冲突

如果端口5173被占用，Vite会自动选择其他端口。检查终端输出确认实际端口。

### 依赖安装失败

尝试清除缓存后重新安装：

```bash
npm cache clean --force
rm -rf node_modules
npm install
```

### Electron窗口无法打开

检查Electron是否正确安装：

```bash
npx electron --version
```

### API连接失败

确保后端服务正在运行，并检查API基础URL配置。

## 开发团队

- **王平科** - 主要开发者和架构设计

## 许可证

本项目基于 MIT 许可证开源。