# SMIC Knowledge Agent

> 基于 RAG + LangChain ReAct 架构的中芯国际企业知识库智能问答系统

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)
![React](https://img.shields.io/badge/React-18-61DAFB?logo=react)
![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?logo=fastapi)
![LangChain](https://img.shields.io/badge/LangChain-0.2-green)
![FAISS](https://img.shields.io/badge/Vector%20DB-FAISS-orange)
![License](https://img.shields.io/badge/License-MIT-lightgrey)

## 项目简介

以中芯国际（SMIC）为知识库载体，构建多工具 ReAct Agent 系统，能够回答企业研报、年报及财务数据相关问题。

**三种能力：**
- **语义检索**：从 9 份研报 / 年报 PDF 中精准定位相关段落（RAG + FAISS）
- **财务查询**：自然语言转 SQL，查询 2022–2024 年结构化季度财务数据
- **文本摘要**：对长段原文进行结构化要点提炼

## Demo

![对话演示](assets/demo.gif)

> Agent 推理过程透明可查，每次回答均可展开查看调用了哪些工具、输入输出是什么。

| 界面总览 | Agent 推理步骤 |
|:---:|:---:|
| ![主界面](assets/ScreenShot-main.png) | ![推理步骤](assets/ScreenShot-steps.png) |

## 技术架构

```
用户输入
    │
    ▼
ReAct Agent（LangChain AgentExecutor）
    │
    ├── knowledge_retrieval  →  FAISS 向量库（PDF 研报 + 年报）
    │                               ↑
    │                         text-embedding-v2（阿里云百炼）
    │
    ├── sql_query            →  SQLite 财务数据库
    │                           （2022–2024 季度：营收 / 毛利率 / 产能等）
    │
    └── text_summarize       →  LLM 摘要（qwen-plus）
    │
    ▼
React 前端（Vite）+ FastAPI 后端
```

## 目录结构

```
smic-knowledge-agent/
├── src/
│   ├── config.py            # 全局配置（支持百炼 / OpenAI 双后端）
│   ├── prompts.py           # Prompt 模板
│   ├── document_loader.py   # PDF 加载 + FAISS 索引构建
│   ├── tools.py             # 三个 LangChain 工具定义
│   └── agent.py             # ReAct Agent 封装
├── frontend/                # React + TypeScript 前端
│   └── src/
│       ├── components/      # ChatArea / ChatMessage / Sidebar 等 6 个组件
│       ├── hooks/useChat.ts # 聊天业务逻辑
│       └── lib/api.ts       # FastAPI HTTP 客户端
├── pdf_reports/             # 中芯国际研报 & 年报 PDF（9 份）
├── data/                    # SQLite 财务数据库（init_db.py 生成）
├── assets/                  # README 截图 / GIF
├── app.py                   # Streamlit 备用前端
├── api.py                   # FastAPI 后端
├── build_index.py           # 构建向量索引
└── init_db.py               # 初始化财务数据库
```

## 快速开始

### 1. 克隆项目

```bash
git clone https://github.com/your-username/smic-knowledge-agent.git
cd smic-knowledge-agent
```

### 2. 安装 Python 依赖

```bash
pip install -r requirements.txt
```

### 3. 配置 API Key

```bash
cp .env.example .env
# 编辑 .env，填入阿里云百炼 Key 或 OpenAI Key
```

`.env` 配置示例：

```env
# 方案一：阿里云百炼（推荐，国内稳定，有免费额度）
BAILIAN_API_KEY=sk-your-key
BAILIAN_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
BAILIAN_CHAT_MODEL=qwen-plus
BAILIAN_EMBEDDINGS_MODEL=text-embedding-v2

# 方案二：OpenAI（备用）
# OPENAI_API_KEY=sk-your-key
```

### 4. 初始化数据库 & 向量索引

```bash
python init_db.py      # 创建 SQLite 财务数据库
python build_index.py  # 向量化 9 份 PDF，约需 1–2 分钟
```

### 5. 启动服务

**后端（FastAPI）：**

```bash
python api.py
# → http://localhost:8000
```

**前端（React）：**

```bash
cd frontend
npm install
npm run dev
# → http://localhost:5173
```

访问 `http://localhost:5173` 即可使用。

## 数据说明

### PDF 知识库（9 份）

| 类型 | 文件 |
|------|------|
| 年报 | 中芯国际 2024 年度报告 |
| 研报 | 光大证券、华泰证券、国信证券、兴证国际、东方证券、中原证券、上海证券 季报点评 / 深度报告 |
| 调研纪要 | 中芯国际机构调研纪要 |

### 财务数据库（SQLite）

包含 2022–2024 年季度数据，字段覆盖：营收、毛利率、净利润、产能利用率、各区域 / 工艺节点 / 终端市场收入占比。

## 技术要点

### RAG 流程

| 环节 | 实现 |
|------|------|
| 文档加载 | PyPDF，保留页码 metadata |
| 文本切分 | RecursiveCharacterTextSplitter，chunk_size=800，overlap=100 |
| 向量化 | text-embedding-v2（百炼）/ text-embedding-3-small（OpenAI）|
| 索引 | FAISS 内积索引，持久化到磁盘 |
| 检索 | 余弦相似度 Top-4 |

### ReAct Agent

```
Thought  → 分析问题，决定调用哪个工具
Action   → knowledge_retrieval / sql_query / text_summarize
Observation → 获取工具返回结果
→ 循环，直至输出 Final Answer
```

配置 `max_iterations=8` 防止死循环，`handle_parsing_errors=True` 容错处理。

### 双 API 后端

在 `.env` 中配置对应 Key 即可自动切换，无需修改代码：

| 后端 | 对话模型 | Embedding |
|------|---------|-----------|
| 阿里云百炼 | qwen-plus / qwen-max | text-embedding-v2 |
| OpenAI | gpt-4o-mini / gpt-4o | text-embedding-3-small |

## 示例问题

- 中芯国际 2024 年全年营收是多少？
- 2024 年各季度的毛利率走势如何？
- 28nm 及以下先进制程的收入占比变化？
- 分析师对中芯国际的评级和目标价是多少？
- 总结一下中芯国际主要的风险因素

## License

MIT
