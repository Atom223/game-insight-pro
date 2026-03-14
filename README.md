# GameInsight Pro 系统部署启动操作手册

GameInsight Pro 是一个基于 AI 大模型的游戏测评分析系统，支持上传游戏截图或视频，自动生成包含美术风格、核心玩法、商业化评估等多维度的专业测评报告。

本文档将指导您如何在本地环境中部署并启动该系统。

## 一、 环境准备

在开始之前，请确保您的系统已安装以下软件：

*   **Python 3.8+**: 后端服务运行环境。
*   **Node.js** (可选): 如果您需要修改前端代码（当前版本为纯静态 HTML/JS，可直接运行）。
*   **Redis** (可选): 用于任务队列和缓存（若未安装，系统会自动降级运行）。
*   **Git**: 用于克隆代码仓库。

## 二、 后端服务部署 (Backend)

后端服务基于 FastAPI 框架，负责处理文件上传、大模型调用及报告生成。

### 1. 进入后端目录
```bash
cd backend
```

### 2. 创建并激活虚拟环境
为了避免依赖冲突，建议使用 Python 虚拟环境。

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows:**
```bash
python -m venv venv
.\venv\Scripts\activate
```

### 3. 安装依赖
```bash
pip install -r requirements.txt
```
*如果目录下没有 `requirements.txt`，请手动安装核心依赖：*
```bash
pip install fastapi uvicorn sqlalchemy python-multipart aiofiles openai json_repair redis requests
```

### 4. 配置环境变量
系统默认使用 `.env` 文件进行配置。在 `backend` 目录下创建 `.env` 文件（如果不存在），并填写以下内容：

```env
# 基础配置
APP_NAME=GameInsight Pro
DEBUG=True

# 大模型配置 (必须配置)
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=glm-5  # 或 gpt-4o
OPENAI_BASE_URL=https://maas-api.ai-yuanjing.com/openapi/compatible-mode/v1

# 数据库配置 (默认使用 SQLite，无需修改)
DATABASE_URL=sqlite:///./gameinsight.db

# 跨域配置 (允许前端访问)
ALLOWED_ORIGINS=["*"]
```

### 5. 启动后端服务
```bash
# 开发模式启动 (支持热重载)
python -m app.main
```
*   服务启动后，默认监听地址为：`http://0.0.0.0:8888`
*   API 文档地址：`http://localhost:8888/docs`

---

## 三、 前端服务部署 (Frontend)

前端为静态网页应用，可以使用任何静态文件服务器启动。

### 1. 返回项目根目录
```bash
cd ..
```

### 2. 启动前端服务
使用 Python 内置的 HTTP 服务器即可快速启动：

```bash
# 默认在 8080 端口启动
python3 -m http.server 8080
```

---

## 四、 访问系统

1.  打开浏览器，访问首页：
    👉 **http://localhost:8080/**

2.  点击 **"🚀 开始免费测评"** 按钮进入测评页面。

3.  **配置 API Key** (首次使用)：
    *   在测评页面右上角，点击 **"配置 API"**。
    *   输入您的大模型 API Key 和 Base URL。
    *   保存后即可开始使用真实 AI 分析功能。

---

## 五、 常见问题排查

### 1. 无法上传文件或分析失败
*   **检查后端服务**：确保后端终端没有报错，且服务正在运行。
*   **检查 API 配置**：确认前端设置中的 API 地址是否为 `http://localhost:8888`。
*   **查看日志**：查看后端终端输出的日志，搜索 `ERROR` 关键字。

### 2. 生成报告一直卡住
*   **耐心等待**：深度分析模式下，大模型生成长文本可能需要 **3-10 分钟**。
*   **检查超时**：系统已配置 10 分钟超时，如果网络极差导致超时，请尝试切换网络或降低分析等级（如选择“简单版”）。

### 3. 页面显示 "Failed to fetch"
*   这通常意味着前端无法连接到后端。请检查后端服务是否已启动，以及端口 `8888` 是否被占用。

### 4. 端口被占用
如果启动服务时提示端口被占用，请先终止占用进程：
```bash
# 查找占用 8888 端口的进程
lsof -i :8888
# 终止进程 (PID 为进程号)
kill -9 <PID>
```

---

## 六、 目录结构说明

```
游戏测评系统/
├── analysis.html          # 测评主页面
├── index.html             # 系统首页 (Landing Page)
├── analysis-script-new.js # 前端核心逻辑
├── analysis-style.css     # 全局样式表
├── backend/               # 后端服务目录
│   ├── app/               # 后端应用代码
│   │   ├── api/           # API 接口路由
│   │   ├── models/        # 数据库模型
│   │   ├── services/      # 业务逻辑
│   │   ├── ai/            # 大模型调用逻辑
│   │   └── main.py        # 程序入口
│   ├── uploads/           # 上传文件存储目录
│   ├── gameinsight.db     # SQLite 数据库文件
│   └── requirements.txt   # Python 依赖列表
└── README.md              # 本手册
```
