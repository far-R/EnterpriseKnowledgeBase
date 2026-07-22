# 企业私有知识库文档系统

基于 LlamaIndex + DeepSeek + BGE Embedding + Chroma 的企业私有知识库智能问答系统。

## 技术栈

| 层级 | 技术                            |
|------|-------------------------------|
| 后端框架 | FastAPI (Python 3.11)         |
| 核心编排 | LlamaIndex 0.12               |
| Embedding | BAAI/bge-large-zh-v1.5 (本地部署) |
| 向量数据库 | Chroma (本地持久化)                |
| 大模型 | DeepSeek API                  |
| 前端 | Vue 3 + Element Plus + Vite   |

## 快速启动

### 1. 后端

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate      # Windows
# source .venv/bin/activate  # Linux/Mac

pip install -r requirements.txt

# 编辑 .env 填入 DeepSeek API Key
# DEEPSEEK_API_KEY=sk-your-key

# 初始化（创建目录 + 默认管理员账号）
python -m app.scripts.init

# 启动服务
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 2. 下载 Embedding 模型

从 ModelScope 下载模型（国内推荐）：
```
https://modelscope.cn/models/BAAI/bge-large-zh-v1.5
```
放入 `backend/models/bge-large-zh-v1.5/` 目录。

### 3. 前端

```bash
cd frontend
npm install
npm run dev
```

浏览器访问 http://localhost:5173

### 4. 默认账号

- 用户名: `admin`
- 密码: `admin123`

## 项目结构

```
enterprise-knowledge-base/
├── backend/          # FastAPI 后端
│   ├── app/
│   │   ├── api/      # API 路由
│   │   ├── core/     # 核心引擎（Embedding/检索/问答）
│   │   ├── models/   # 数据模型
│   │   ├── services/ # 业务服务
│   │   └── utils/    # 工具
│   ├── data/         # 运行时数据
│   ├── models/       # Embedding 模型
│   └── requirements.txt
├── frontend/         # Vue 3 前端
│   └── src/
│       ├── views/    # 页面
│       ├── components/  # 组件
│       ├── stores/   # 状态管理
│       └── api/      # API 封装
├── plan.md           # 需求文档
└── design.md         # 设计文档
```
