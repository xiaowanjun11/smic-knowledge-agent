"""
FastAPI 后端 API
为 React 前端提供 RESTful 接口，包装 KnowledgeAgent
"""
import os
import importlib
from contextlib import asynccontextmanager
from typing import List, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel


# ── 全局状态 ──────────────────────────────────────────────────────────────────
_agent = None
_current_key: str = ""
_current_model: str = ""


def _apply_and_reload(api_key: str = "", model: str = "") -> bool:
    """
    将新的 API Key / 模型写入环境变量，并重载 config + agent 模块。
    返回 True 表示设置发生了变化，需要重新初始化 Agent。
    """
    global _current_key, _current_model

    changed = (api_key and api_key != _current_key) or (model and model != _current_model)

    if api_key:
        # 根据 Base URL 区分百炼还是 OpenAI
        if os.getenv("BAILIAN_BASE_URL"):
            os.environ["BAILIAN_API_KEY"] = api_key
        else:
            os.environ["OPENAI_API_KEY"] = api_key
        _current_key = api_key

    if model:
        os.environ["CHAT_MODEL"] = model
        _current_model = model

    if changed:
        # 重载 config 使新环境变量生效，再重载 agent 使其 import 到最新 config
        import src.config
        import src.agent
        importlib.reload(src.config)
        importlib.reload(src.agent)

    return changed


def get_agent(api_key: str = "", model: str = ""):
    global _agent

    changed = _apply_and_reload(api_key, model)

    if _agent is None or changed:
        import src.agent as agent_module
        _agent = agent_module.KnowledgeAgent()
        _agent.initialize()

    return _agent


# ── FastAPI 应用 ───────────────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时不主动初始化 Agent，保持懒加载
    yield


app = FastAPI(title="SMIC Knowledge Agent API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Pydantic 模型 ─────────────────────────────────────────────────────────────
class HistoryMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    question: str
    history: List[HistoryMessage] = []
    api_key: Optional[str] = None
    model: Optional[str] = None


class RebuildRequest(BaseModel):
    api_key: Optional[str] = None


# ── 路由 ──────────────────────────────────────────────────────────────────────
@app.get("/health")
async def health():
    return {"status": "ok", "message": "SMIC Knowledge Agent API is running"}


@app.post("/chat")
async def chat(request: ChatRequest):
    try:
        agent = get_agent(
            api_key=request.api_key or "",
            model=request.model or "",
        )
        result = agent.chat(request.question)

        if result.get("error"):
            return {"answer": "", "steps": [], "error": result["error"]}

        steps = agent.format_steps_for_display(result["steps"])
        return {"answer": result["answer"], "steps": steps, "error": None}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/rebuild-index")
async def rebuild_index(request: RebuildRequest):
    global _agent
    try:
        if request.api_key:
            _apply_and_reload(api_key=request.api_key)

        import shutil
        import src.config as cfg
        import importlib
        importlib.reload(cfg)

        from src.document_loader import get_or_build_vectorstore

        if cfg.VECTORSTORE_DIR.exists():
            shutil.rmtree(cfg.VECTORSTORE_DIR)

        get_or_build_vectorstore()
        _agent = None  # 重置 Agent，下次请求时自动加载新索引

        return {"message": "向量索引重建成功 / Vector index rebuilt successfully"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ── 本地启动入口 ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True)
