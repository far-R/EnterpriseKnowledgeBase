# 企业私有知识库智能问答系统

基于 **RAG（检索增强生成）** 架构的企业私有知识库问答系统。上传企业文档后，系统自动完成解析、切片、向量化与索引；用户可用自然语言提问，系统从有权访问的知识库中混合检索相关片段，交由大模型生成**带来源引用**的回答。

后端采用 FastAPI + LlamaIndex + Chroma，Embedding 模型本地推理（数据不出内网），大模型通过 DeepSeek API 调用；前端为 Vue 3 + Element Plus 的单页应用。全部数据基于文件存储，**无需安装任何数据库**，开箱即用。

## ✨ 功能特性

- **智能问答（RAG）**：多轮对话、答案来源引用、相似问题推荐、多文档摘要
- **混合检索**：语义向量检索 + jieba 关键词检索加权融合，权重系数可在线调整
- **知识库路由**：支持手动指定检索的知识库分类，或开启自动模式由 LLM 决策路由到最相关的知识库
- **文档管理**：支持 PDF / Word / Excel / TXT / Markdown / HTML 六种格式，文档版本管理、分类树组织、切片预览与索引重建
- **权限体系**：JWT 认证 + RBAC 四角色（超级管理员 / 运维管理员 / 普通员工 / 访客），细粒度 `资源:动作` 权限控制，知识库按角色隔离访问
- **运维审计**：操作日志、问答记录与统计、系统仪表盘
- **系统设置**：切片大小、检索参数、问答模型等运行时参数在线调整
- **轻量部署**：用户 / 文档元数据 / 日志均为 JSON 文件存储，向量库 Chroma 本地持久化，Embedding 全局单例 CPU 推理

## 📸 界面预览

**智能问答**——多轮对话、答案来源引用、检索范围支持「全部 / 自动（LLM 路由）/ 指定知识库」：

![智能问答](image/agent.png)

**首页仪表盘**——系统概览、最近上传、快捷操作：

![首页仪表盘](image/cover.png)

## 🏗 系统架构

```
┌─────────────────────────────────────────────────────────┐
│                 Vue 3 + Element Plus 前端                 │
│   问答对话 │ 文档管理 │ 知识库 │ 用户/角色 │ 日志 │ 设置      │
└──────────────────────────┬──────────────────────────────┘
                           │ HTTP (JWT)
┌──────────────────────────▼──────────────────────────────┐
│                    FastAPI 后端（三层）                    │
│  api/v1/*   路由 + PermissionChecker 细粒度鉴权            │
│  services/* 业务编排（认证/文档/索引/问答/日志/设置）        │
│  core/*     纯 RAG 引擎（不依赖 FastAPI）                  │
│    ├─ DocumentProcessor  文档解析（6 种格式）              │
│    ├─ TextSplitter       文本切片                         │
│    ├─ BGEEmbedding       本地向量化（全局单例）             │
│    ├─ IndexManager       Chroma 集合管理（按分类隔离）      │
│    ├─ HybridRetriever    语义 + 关键词混合检索             │
│    ├─ KnowledgeRouter    LLM 知识库自动路由               │
│    └─ QueryEngine        上下文构建 + 答案生成             │
└────────┬─────────────────────────────┬──────────────────┘
         │                             │
┌────────▼────────┐          ┌─────────▼─────────┐
│ Chroma 向量库    │          │ DeepSeek API      │
│ + JSON 文件存储  │          │ （LLM 生成/路由）  │
└─────────────────┘          └───────────────────┘
```

## 🛠 技术栈

| 层级 | 技术 |
|------|------|
| 后端框架 | FastAPI（Python 3.11） |
| RAG 编排 | LlamaIndex 0.12（Embedding / 切片 / 文档解析） |
| LLM 调用 | LangChain + langchain-deepseek（问答生成 / 路由决策） |
| Embedding | BAAI/bge-base-zh-v1.5（本地部署，CPU 推理） |
| 向量数据库 | Chroma（本地持久化，按知识库分类隔离集合） |
| 中文分词 | jieba（关键词检索） |
| 认证 | JWT（python-jose）+ bcrypt 密码哈希 |
| 前端 | Vue 3 + Element Plus + Pinia + Vite |
| 数据存储 | JSON 文件（用户 / 元数据 / 日志），无数据库依赖 |

## 🚀 快速开始

### 环境要求

- Python 3.11+
- Node.js 18+
- DeepSeek API Key（[platform.deepseek.com](https://platform.deepseek.com) 申请）

### 1. 启动后端

```bash
cd backend

# 创建并激活虚拟环境
python -m venv .venv
source .venv/bin/activate        # Linux / macOS
# .venv\Scripts\activate         # Windows

pip install -r requirements.txt
```

### 2. 下载 Embedding 模型

从 ModelScope 下载（国内推荐）：

```bash
# 方式一：modelscope CLI
pip install modelscope
modelscope download --model BAAI/bge-base-zh-v1.5 --local_dir ./models/bge-base-zh-v1.5

# 方式二：git clone
git lfs install
git clone https://modelscope.cn/models/BAAI/bge-base-zh-v1.5.git models/bge-base-zh-v1.5
```

模型默认放置在 `backend/models/bge-base-zh-v1.5/`，也可通过 `.env` 中的 `EMBEDDING_MODEL_PATH` 指向任意目录。若路径不存在，首次运行会尝试从 HuggingFace 在线下载。

### 3. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env，至少填入 DEEPSEEK_API_KEY
```

### 4. 初始化并启动

```bash
# 初始化：创建数据目录 + 默认管理员账号 + 预设角色
python -m app.scripts.init

# 启动服务（必须在 backend/ 目录下执行，相对路径以此为基准解析）
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 5. 启动前端

```bash
cd frontend
npm install
npm run dev
```

浏览器访问 <http://localhost:5173>（开发服务器已配置代理，`/api` 自动转发到后端 8000 端口）。

### 默认账号

| 用户名 | 密码 | 角色 |
|--------|------|------|
| `admin` | `admin123` | 超级管理员 |

> ⚠️ 生产部署前请务必修改默认密码，并在 `.env` 中设置强随机 `JWT_SECRET`。

## ⚙️ 配置说明

`backend/.env` 支持的主要配置项（完整默认值见 `app/config.py`）：

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `DEEPSEEK_API_KEY` | DeepSeek API 密钥（**必填**） | 空 |
| `DEEPSEEK_MODEL` | 问答使用的大模型 | `deepseek-v4-flash` |
| `ROUTER_MODEL` | 知识库自动路由使用的小模型 | `deepseek-v4-flash` |
| `EMBEDDING_MODEL_PATH` | 本地 Embedding 模型目录 | `models/bge-base-zh-v1.5` |
| `CHUNK_SIZE` / `CHUNK_OVERLAP` | 切片大小 / 重叠字符数 | `512` / `102` |
| `TOP_K` | 检索返回片段数 | `5` |
| `JWT_SECRET` | JWT 签名密钥（生产必改） | `default-secret-change-me` |
| `JWT_EXPIRE_MINUTES` | 登录态有效期（分钟） | `480` |

切片、检索权重（alpha）、问答历史轮数等参数也可登录后在 **系统设置** 页面在线调整，无需重启服务。

## 📁 项目结构

```
EnterpriseKnowledgeBase/
├── backend/                  # FastAPI 后端
│   ├── app/
│   │   ├── api/v1/           # 路由层：认证/用户/文档/问答/检索/索引/日志/设置
│   │   ├── core/             # RAG 引擎：解析/切片/Embedding/索引/检索/路由/问答
│   │   ├── services/         # 业务编排层
│   │   ├── models/           # Pydantic 数据模型
│   │   ├── utils/            # JSON 存储 / 分类树 / 日志工具
│   │   ├── scripts/          # 初始化脚本
│   │   ├── config.py         # 全局配置（.env + 环境变量）
│   │   └── main.py           # 应用入口
│   ├── data/                 # 运行时数据（自动创建，不纳入版本控制）
│   │   ├── chroma_db/        # Chroma 向量库持久化
│   │   ├── documents/        # 文档原文件（按版本存储）+ 元数据
│   │   ├── logs/             # 操作日志 / 问答日志（JSONL）
│   │   └── users.json        # 用户 / 角色 / 权限
│   ├── models/               # 本地 Embedding 模型（自行下载）
│   ├── .env.example          # 环境变量模板
│   └── requirements.txt
└── frontend/                 # Vue 3 前端
    └── src/
        ├── api/              # axios 封装（自动携带 JWT，统一错误处理）
        ├── views/            # 页面：仪表盘/问答/文档/知识库/检索/日志/用户/设置
        ├── components/       # 布局 / 文档 / 问答 / 权限组件
        ├── stores/           # Pinia 状态管理
        ├── router/           # 路由 + 基于角色的页面守卫
        └── styles/           # iOS 风格主题
```

## 🔌 API 概览

所有接口位于 `/api/v1` 前缀下，除登录外均需携带 JWT；写操作由 `PermissionChecker` 做细粒度权限校验。启动后端后可访问 <http://localhost:8000/docs> 查看交互式 API 文档。

| 模块 | 前缀 | 主要能力 |
|------|------|----------|
| 认证 | `/auth` | 登录、获取当前用户信息 |
| 用户管理 | `/users` | 用户 CRUD、角色与权限分配、角色知识库访问控制 |
| 文档管理 | `/documents` | 上传 / 预览 / 下载 / 删除、版本管理、分类树 |
| 智能问答 | `/query` | 单轮问答、多轮对话、文档摘要、问答历史 |
| 检索 | `/search` | 混合检索（语义 + 关键词） |
| 索引管理 | `/index` | 索引重建 / 清理、切片统计 |
| 日志审计 | `/logs` | 操作日志、问答统计 |
| 系统设置 | `/settings` | 运行时参数读取 / 调整 |

## 🧠 核心设计

### 知识库分类隔离

每个知识库分类对应一个独立的 Chroma Collection（命名 `kb_{category_id}`），切片 ID 由 `md5(doc_id_chunkIndex)` 生成。向量的写入、删除、重建均以分类为单位；检索时按用户角色有权访问的 `category_ids` 筛选集合，实现数据隔离。

### 混合检索

```
最终得分 = alpha × 语义相似度（Chroma 向量检索） + (1 - alpha) × 关键词得分（jieba 分词 + 词频匹配）
```

alpha 默认 0.6，可在系统设置中调整。语义检索保证"问法不同也能命中"，关键词检索保证专有名词、编号等精确匹配不丢失。

### Embedding 全局单例

BGE 模型通过 `get_embed_model()` 维护全局单例，首次调用时加载，所有 Service 共享，避免重复加载的耗时与内存开销。查询向量自动添加 BGE 检索指令前缀以提升中文检索效果。

### LLM 知识库路由

自动模式下，`KnowledgeRouter` 将问题与各知识库的摘要目录交给小模型决策，返回应检索的分类及理由，再执行定向检索——避免全库检索带来的噪声与开销。

## ❓ 常见问题

- **模型下载慢 / 失败**：优先使用 ModelScope 源；或手动下载后放入 `EMBEDDING_MODEL_PATH` 指定目录。
- **启动后数据目录报错**：uvicorn 必须在 `backend/` 目录下启动，配置中的相对路径以 `backend/` 为基准解析。
- **需要 GPU 吗**：不需要。bge-base 模型 CPU 推理即可满足中小规模知识库；文档量大时建议关注关键词检索（全量内存匹配）的性能。
- **数据安全**：Embedding 与向量库全部本地运行，仅问答生成与路由决策调用 DeepSeek API（发送检索片段与问题）。涉密场景请自行评估或替换为本地 LLM。

## 📄 开源协议

本项目仅供学习交流使用。