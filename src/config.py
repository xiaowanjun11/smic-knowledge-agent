"""
配置模块：统一管理项目配置，从 .env 文件加载环境变量
支持两种 API 后端：
  - 阿里云百炼（默认，OpenAI 兼容模式）
  - 原生 OpenAI
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# 加载 .env 文件
load_dotenv()

# ── 目录配置 ──────────────────────────────────────────────
BASE_DIR = Path(__file__).parent.parent
PDF_DIR = BASE_DIR / "pdf_reports"
VECTORSTORE_DIR = BASE_DIR / "vectorstore"
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "smic_financial.db"

# ── API 后端配置（优先使用百炼，回退到 OpenAI）─────────────
# 百炼 API（阿里云 DashScope OpenAI 兼容模式）
BAILIAN_API_KEY  = os.getenv("BAILIAN_API_KEY", "")
BAILIAN_BASE_URL = os.getenv("BAILIAN_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1")

# 原生 OpenAI
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

# 自动选择：有百炼 Key 则用百炼，否则用 OpenAI
if BAILIAN_API_KEY:
    API_KEY  = BAILIAN_API_KEY
    BASE_URL = BAILIAN_BASE_URL
    CHAT_MODEL  = os.getenv("CHAT_MODEL",  os.getenv("BAILIAN_CHAT_MODEL", "qwen-plus"))
    EMBED_MODEL = os.getenv("EMBED_MODEL", os.getenv("BAILIAN_EMBEDDINGS_MODEL", "text-embedding-v2"))
else:
    API_KEY  = OPENAI_API_KEY
    BASE_URL = None   # 使用 OpenAI 默认地址
    CHAT_MODEL  = os.getenv("CHAT_MODEL",  "gpt-4o-mini")
    EMBED_MODEL = os.getenv("EMBED_MODEL", "text-embedding-3-small")

# ── RAG 配置 ──────────────────────────────────────────────
CHUNK_SIZE = 800        # 每个文本块的最大字符数
CHUNK_OVERLAP = 100     # 相邻块的重叠字符数，保证上下文连续性
TOP_K = 4               # 检索时返回最相关的前 K 个文档块

# ── Agent 配置 ────────────────────────────────────────────
AGENT_MAX_ITERATIONS = 8    # ReAct 最大推理步数，防止死循环
AGENT_VERBOSE = True        # 是否打印 Agent 推理过程（调试用）
