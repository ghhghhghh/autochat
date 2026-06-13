# 电商客服自动化工作台

一款桌面端聚合型智能客服工作台，通过 Electron 内嵌浏览器 + Python 自动化 + 大模型记忆，实现一站式的多店铺管理和 AI 辅助回复。

## 技术架构

```
┌─────────────────────────────────────────────────────────────┐
│                    Electron 桌面应用                         │
│  ┌─────────────┐  ┌──────────────────────────────────────┐ │
│  │   Vue 3 前端 │  │     BrowserView (内嵌浏览器)         │ │
│  │  Element Plus│  │  ┌────────┐ ┌────────┐ ┌────────┐   │ │
│  │  Pinia 状态  │  │  │ 淘宝   │ │ 京东   │ │ 拼多多 │   │ │
│  │  TypeScript  │  │  └────────┘ └────────┘ └────────┘   │ │
│  └─────────────┘  └──────────────────────────────────────┘ │
│         ▲ IPC                               ▲ CDP          │
└─────────┼───────────────────────────────────┼──────────────┘
          │                                   │
┌─────────▼───────────────────────────────────▼──────────────┐
│                  Python FastAPI 后端                        │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐│
│  │ Agent 服务   │  │ Playwright  │  │   Chroma 向量库     ││
│  │ (LangChain)  │  │ (浏览器操作)│  │   (客户记忆)       ││
│  └─────────────┘  └─────────────┘  └─────────────────────┘│
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐│
│  │   SQLite    │  │  脚本执行器 │  │   加密服务          ││
│  │  (配置库)   │  │  (.py 动态) │  │  (API密钥保护)     ││
│  └─────────────┘  └─────────────┘  └─────────────────────┘│
└────────────────────────────────────────────────────────────┘
```

## 技术栈及作用

### 前端技术

| 技术 | 版本 | 作用 |
|------|------|------|
| **Vue 3** | 3.4+ | 前端框架，使用Composition API构建响应式UI |
| **Element Plus** | 2.5+ | UI组件库，提供按钮、表格、对话框等组件 |
| **TypeScript** | 5.3+ | 类型安全，减少运行时错误 |
| **Vite** | 5 | 构建工具，快速热重载开发 |
| **Pinia** | 2 | 状态管理，管理平台/模型/设置等全局状态 |
| **Vue Router** | 4 | 路由管理，页面切换（平台/设置/脚本管理） |
| **Axios** | 1.6+ | HTTP客户端，与后端API通信 |

### 后端技术

| 技术 | 版本 | 作用 |
|------|------|------|
| **FastAPI** | 0.110+ | Web框架，提供RESTful API接口 |
| **SQLAlchemy** | 2.0 | ORM，异步数据库操作 |
| **aiosqlite** | 0.20+ | SQLite异步驱动，存储配置数据 |
| **Playwright** | 1.40+ | 浏览器自动化，操作电商平台网页 |
| **LangChain** | 0.3+ | AI框架，构建Agent工作流 |
| **Chroma** | 0.5+ | 向量数据库，存储客户交互记忆 |
| **cryptography** | 42+ | 加密库，保护API密钥安全 |

### 桌面端技术

| 技术 | 版本 | 作用 |
|------|------|------|
| **Electron** | 28.x | 桌面应用框架，整合前端和后端 |
| **vite-plugin-electron** | 0.28+ | Vite插件，集成Electron开发 |
| **BrowserView** | - | Electron组件，内嵌浏览器显示平台网页 |

### AI与记忆技术

| 技术 | 版本 | 作用 |
|------|------|------|
| **LangChain** | 0.3+ | AI应用框架，构建智能Agent |
| **LangGraph** | 0.2+ | Agent工作流，管理对话状态 |
| **Chroma** | 0.5+ | 向量数据库，语义搜索客户记忆 |
| **sentence-transformers** | 2.7+ | 文本嵌入，生成向量表示 |

## 运行流程

### 整体运行流程

```
用户启动应用
    ↓
Electron主进程启动
    ↓
启动Python后端服务 (FastAPI)
    ↓
初始化数据库 (SQLite)
    ↓
初始化Agent服务 (Playwright + LangChain)
    ↓
加载Vue前端界面
    ↓
用户操作界面
    ↓
前端通过IPC与主进程通信
    ↓
主进程通过HTTP与后端通信
    ↓
后端执行业务逻辑
```

### 自动回复流程

```
用户点击"启动自动回复"
    ↓
后端启动轮询任务 (每个平台独立)
    ↓
定期检测未读消息 (Playwright)
    ↓
发现新消息
    ↓
获取客户信息
    ↓
检索客户记忆 (Chroma向量库)
    ↓
调用大模型生成回复 (LangChain)
    ↓
判断置信度
    ↓
├── 高置信度 → 自动发送回复
└── 低置信度 → 人工确认后发送
    ↓
保存对话摘要到记忆库
```

### 浏览器操作流程

```
Agent需要查询数据
    ↓
分析客户问题类型
    ↓
├── 快递查询 → 导航到快递网站 → 提取物流信息
├── 订单查询 → 在当前页面查找订单信息
├── 商品信息 → 获取商品详情
└── 截图请求 → 截取页面截图
    ↓
将查询结果传给大模型
    ↓
生成包含数据的回复
```

## 项目结构

```
autochat/
├── package.json              # 项目配置
├── vite.config.ts            # Vite配置（集成Electron）
├── tsconfig.json             # TypeScript配置
├── index.html                # 入口HTML
├── electron/                 # Electron主进程
│   ├── main.ts              # 主进程入口
│   └── preload.ts           # 预加载脚本
├── src/                      # Vue前端
│   ├── main.ts              # Vue入口
│   ├── App.vue              # 根组件
│   ├── api/                 # API请求封装
│   ├── components/          # 公共组件
│   │   ├── MainLayout.vue  # 主布局
│   │   ├── TopBar.vue      # 顶部栏
│   │   ├── LeftNav.vue     # 左侧导航
│   │   └── BrowserToolbar.vue # 浏览器工具栏（含自动回复控制）
│   ├── views/               # 页面组件
│   │   ├── platforms/       # 平台管理
│   │   ├── settings/        # 设置
│   │   └── scripts/         # 脚本管理
│   ├── stores/              # Pinia状态管理
│   ├── hooks/               # 组合式函数
│   ├── router/              # 路由配置
│   ├── types/               # TypeScript类型
│   └── styles/              # 样式
├── python_backend/           # Python后端
│   ├── main.py              # FastAPI入口
│   ├── config.py            # 配置管理
│   ├── requirements.txt     # Python依赖
│   ├── models/              # 数据模型层
│   ├── views/               # 路由/视图层
│   ├── controllers/         # 业务逻辑层
│   ├── services/            # 服务层
│   │   ├── encryption.py   # 加密服务
│   │   ├── script_runner.py # 脚本执行器
│   │   └── memory_service.py # 记忆服务
│   ├── schemas/             # 数据校验
│   ├── agent/               # Agent服务
│   │   ├── agent_service.py # Agent主服务
│   │   ├── chat_agent.py    # 聊天Agent
│   │   ├── message_detector.py # 消息检测器
│   │   └── browser_tools.py # 浏览器工具集
│   └── mcp/                 # MCP工具层
│       └── playwright_client.py # Playwright客户端
└── 电商客服自动化.md          # 开发设计文档
```

## 快速开始

### 环境要求
- Node.js 18+
- Python 3.11+
- pnpm

### 1. 安装依赖

```bash
# 安装前端和Electron依赖
pnpm install

# 安装Python后端依赖
cd python_backend
pip install -r requirements.txt
cd ..
```

### 2. 启动开发环境

```bash
pnpm dev
```

该命令会自动启动：
- Vite开发服务器（自动选择可用端口）
- Electron桌面应用
- Python后端 (http://127.0.0.1:5000)

### 3. 使用应用

**界面布局**：
```
+--------------------------------------------------+
| 顶部栏：应用标题 | 当前平台 | 后端状态 | 设置     |
+--------+-----------------------------------------+
| 左侧   | 浏览器工具栏：[<] [>] [↻] [地址栏] [自动回复] |
| 平台   +-----------------------------------------+
| 导航   | BrowserView（平台网页）                  |
|        | 或 Vue页面（设置/脚本管理）              |
+--------+-----------------------------------------+
```

## 核心功能

### 1. 多平台管理
- 支持淘宝、京东、拼多多等多个电商平台
- 每个平台独立的BrowserView和session
- 平台登录状态持久化

### 2. 智能自动回复
- **独立控制**：每个平台可单独启动/停止自动回复
- **消息检测**：自动检测未读消息
- **智能回复**：调用大模型生成个性化回复
- **记忆管理**：为每个客户维护独立的对话记忆

### 3. 浏览器操作
- 通过Playwright自动化操作浏览器
- 支持查询快递、订单、商品信息
- 支持截图发送给客户

### 4. 大模型集成
- 支持OpenAI、Claude、本地模型
- 可配置API地址、密钥、模型参数
- 支持测试连接功能

## 使用流程

### 第一步：配置大模型
```
设置 → 大模型配置 → 添加模型
- 填写API密钥
- 选择模型（如gpt-4o）
- 点击"测试"验证连接
- 设为默认模型
```

### 第二步：添加平台
```
点击左侧"+" → 平台管理 → 添加平台
- 名称：拼多多店铺
- 标识：pdd
- URL：https://mms.pinduoduo.com
```

### 第三步：登录平台
```
点击左侧平台图标 → 在右侧浏览器中登录
登录状态会自动保存
```

### 第四步：启动自动回复
```
点击工具栏"启动自动回复"按钮
- 每个平台独立控制
- 自动检测未读消息
- 调用大模型生成回复
- 自动发送或人工确认
```

## API文档

启动后端后访问：http://127.0.0.1:5000/docs

### 主要API端点

#### 平台管理
- `GET /api/v1/platforms` - 获取所有平台
- `POST /api/v1/platforms` - 创建/更新平台
- `DELETE /api/v1/platforms/{key}` - 删除平台

#### 大模型管理
- `GET /api/v1/models` - 获取所有模型
- `POST /api/v1/models` - 创建模型
- `PUT /api/v1/models/{id}` - 更新模型
- `DELETE /api/v1/models/{id}` - 删除模型
- `PATCH /api/v1/models/{id}/default` - 设置默认模型
- `POST /api/v1/models/test` - 测试模型连接
- `POST /api/v1/models/{id}/test` - 测试已保存模型连接

#### 脚本管理
- `GET /api/v1/scripts` - 获取脚本列表
- `POST /api/v1/scripts/upload` - 上传脚本
- `POST /api/v1/scripts/run` - 运行脚本
- `DELETE /api/v1/scripts/{id}` - 删除脚本

#### Agent对话
- `POST /api/v1/agent/{platform_key}/chat` - 向Agent发送消息
- `POST /api/v1/agent/{platform_key}/start` - 启动自动回复
- `POST /api/v1/agent/{platform_key}/stop` - 停止自动回复
- `GET /api/v1/agent/status` - 获取Agent服务状态
- `GET /api/v1/agent/{platform_key}/memory/{customer_name}` - 获取客户记忆

#### WebSocket
- `ws://127.0.0.1:5000/ws` - 实时事件推送

## 生产构建

### 构建应用
```bash
pnpm build
```

### 打包应用
```bash
pnpm build:electron
```

## 开发规范

1. **不使用emoji**，优先使用Element Plus图标
2. **大页面提取组件及hooks**，单个页面不超过1500行
3. **页面格式**: `src/views/xxx/xxx.vue`，组件放在对应目录的components文件夹
4. **后端采用MVC模式**: models/ views/ controllers/
5. **API接口符合RESTful规范**，统一响应格式

## Electron IPC接口

### 主进程 → 渲染进程
- `python-event` - Python后端事件推送

### 渲染进程 → 主进程
- `switch-platform` - 切换平台BrowserView
- `hide-browser-views` - 隐藏所有BrowserView
- `go-back` - 浏览器后退
- `go-forward` - 浏览器前进
- `refresh-page` - 刷新页面
- `navigate-to` - 导航到指定URL
- `get-navigation-state` - 获取导航状态
- `check-backend-status` - 检查后端状态
- `restart-backend` - 重启后端

## 许可证

MIT
