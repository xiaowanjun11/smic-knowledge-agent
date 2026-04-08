"""
Streamlit 对话式前端应用
企业知识库智能 Agent — 基于 RAG + LangChain ReAct
"""
import os
import sys
import streamlit as st
from pathlib import Path

# ── 页面基础配置（必须是第一个 Streamlit 命令）────────────────────────────────
st.set_page_config(
    page_title="中芯国际知识库 Agent",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── 自定义 CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
.tool-step {
    background: #f0f4ff;
    border-left: 3px solid #4f8ef7;
    padding: 8px 12px;
    margin: 4px 0;
    border-radius: 0 6px 6px 0;
    font-size: 13px;
}
.tool-name {
    font-weight: bold;
    color: #2563eb;
}
.answer-box {
    background: #f0fdf4;
    border-left: 3px solid #22c55e;
    padding: 10px 14px;
    border-radius: 0 6px 6px 0;
}
</style>
""", unsafe_allow_html=True)


# ── 侧边栏：配置区 ─────────────────────────────────────────────────────────────
with st.sidebar:
    st.title("⚙️ 配置")

    # API Key 输入（优先读取百炼，其次 OpenAI）
    env_key = os.getenv("BAILIAN_API_KEY") or os.getenv("OPENAI_API_KEY", "")
    api_key_input = st.text_input(
        "API Key（百炼/OpenAI）",
        value=env_key,
        type="password",
        placeholder="sk-...",
        help="支持阿里云百炼 Key 或 OpenAI Key，也可在 .env 中配置"
    )

    if api_key_input:
        # 根据已有 .env 配置决定写入哪个变量
        if os.getenv("BAILIAN_BASE_URL"):
            os.environ["BAILIAN_API_KEY"] = api_key_input
        else:
            os.environ["OPENAI_API_KEY"] = api_key_input

    st.divider()

    # 模型选择：根据后端自动切换可选列表
    is_bailian = bool(os.getenv("BAILIAN_BASE_URL"))
    if is_bailian:
        model_options = ["qwen-plus", "qwen-turbo", "qwen-max", "qwen-long"]
        default_model = os.getenv("BAILIAN_CHAT_MODEL", "qwen-plus")
        help_text = "百炼模型：qwen-plus 综合性价比最佳，qwen-max 能力最强"
    else:
        model_options = ["gpt-4o-mini", "gpt-4o", "gpt-3.5-turbo"]
        default_model = "gpt-4o-mini"
        help_text = "gpt-4o-mini 速度快、成本低，推荐日常使用"

    default_idx = model_options.index(default_model) if default_model in model_options else 0
    model_choice = st.selectbox("对话模型", model_options, index=default_idx, help=help_text)
    # 模型切换时重置 Agent，确保用新模型重新初始化
    if os.getenv("CHAT_MODEL") and os.getenv("CHAT_MODEL") != model_choice:
        st.session_state["agent"] = None
    os.environ["CHAT_MODEL"] = model_choice

    st.divider()

    # 工具说明
    st.markdown("### 🔧 可用工具")
    st.markdown("""
- **📚 knowledge_retrieval**
  语义检索研报 & 年报 PDF

- **🗃️ sql_query**
  查询财务数据库（营收/毛利率/产能等）

- **📝 text_summarize**
  对长文本进行结构化摘要
""")

    st.divider()

    # 预置问题快速访问
    st.markdown("### 💡 示例问题")
    example_questions = [
        "中芯国际2024年全年营收是多少？",
        "2024年各季度的毛利率走势如何？",
        "中芯国际28nm工艺的市场占比情况？",
        "分析师对中芯国际的评级和目标价是多少？",
        "中芯国际在国产芯片方面有哪些进展？",
        "2024年各区域收入占比分别是多少？",
        "总结一下中芯国际的主要风险因素",
    ]

    for q in example_questions:
        if st.button(q, use_container_width=True, type="secondary"):
            st.session_state["quick_question"] = q

    st.divider()

    # 清空对话
    if st.button("🗑️ 清空对话历史", use_container_width=True):
        st.session_state["messages"] = []
        st.rerun()

    # 重建索引按钮
    if st.button("🔄 重建向量索引", use_container_width=True):
        if "agent" in st.session_state:
            del st.session_state["agent"]
        import shutil
        vectorstore_dir = Path(__file__).parent / "vectorstore"
        if vectorstore_dir.exists():
            shutil.rmtree(vectorstore_dir)
        st.success("索引已清除，下次对话时将自动重建")


# ── 主页面 ─────────────────────────────────────────────────────────────────────
st.title("🏭 中芯国际企业知识库 Agent")
st.caption("基于 RAG + LangChain ReAct | 支持研报检索 · 财务查询 · 文本总结")

# ── Session State 初始化 ───────────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state["messages"] = []

if "agent" not in st.session_state:
    st.session_state["agent"] = None


def get_agent():
    """懒加载 Agent，使用 st.cache_resource 避免重复初始化"""
    if st.session_state["agent"] is None:
        if not os.getenv("OPENAI_API_KEY"):
            return None
        # 动态导入，确保环境变量已设置
        from src.agent import KnowledgeAgent
        agent = KnowledgeAgent()
        with st.spinner("⏳ 正在初始化知识库（首次启动需要构建向量索引，请稍候...）"):
            agent.initialize()
        st.session_state["agent"] = agent
    return st.session_state["agent"]


# ── 渲染历史消息 ───────────────────────────────────────────────────────────────
for msg in st.session_state["messages"]:
    with st.chat_message(msg["role"]):
        if msg["role"] == "assistant":
            # 展示推理步骤（可折叠）
            if msg.get("steps"):
                with st.expander(f"🔍 查看 Agent 推理过程（共 {len(msg['steps'])} 步）", expanded=False):
                    for i, step in enumerate(msg["steps"], 1):
                        st.markdown(f"""
<div class="tool-step">
<span class="tool-name">Step {i} · {step['tool']}</span><br>
<b>输入：</b>{step['input']}<br>
<b>输出：</b>{step['output'][:300]}{'...' if len(step['output']) > 300 else ''}
</div>
""", unsafe_allow_html=True)
            st.markdown(msg["content"])
        else:
            st.markdown(msg["content"])


# ── 处理快捷问题 ───────────────────────────────────────────────────────────────
quick_q = st.session_state.pop("quick_question", None)


# ── 用户输入 ───────────────────────────────────────────────────────────────────
user_input = st.chat_input("请输入你的问题，例如：中芯国际2024年Q3的营收和毛利率是多少？")

# 优先使用快捷问题
question = quick_q or user_input

if question:
    # 检查 API Key
    if not (os.getenv("BAILIAN_API_KEY") or os.getenv("OPENAI_API_KEY")):
        st.error("请先在左侧侧边栏输入 API Key（百炼或 OpenAI）")
        st.stop()

    # 显示用户消息
    with st.chat_message("user"):
        st.markdown(question)
    st.session_state["messages"].append({"role": "user", "content": question})

    # 获取 Agent 并执行
    agent = get_agent()
    if agent is None:
        st.error("Agent 初始化失败，请检查 API Key（百炼或 OpenAI）是否有效")
        st.stop()

    with st.chat_message("assistant"):
        with st.spinner("🤔 Agent 正在思考..."):
            result = agent.chat(question)

        if result["error"]:
            st.error(result["error"])
            answer = f"抱歉，执行过程中遇到错误：{result['error']}"
            steps = []
        else:
            steps = agent.format_steps_for_display(result["steps"])
            answer = result["answer"]

            # 展示推理步骤
            if steps:
                with st.expander(f"🔍 查看 Agent 推理过程（共 {len(steps)} 步）", expanded=True):
                    for i, step in enumerate(steps, 1):
                        st.markdown(f"""
<div class="tool-step">
<span class="tool-name">Step {i} · {step['tool']}</span><br>
<b>输入：</b>{step['input']}<br>
<b>输出：</b>{step['output'][:400]}{'...' if len(step['output']) > 400 else ''}
</div>
""", unsafe_allow_html=True)

            # 展示最终答案
            st.markdown(answer)

    # 保存到历史
    st.session_state["messages"].append({
        "role": "assistant",
        "content": answer,
        "steps": steps if not result.get("error") else [],
    })


# ── 空状态提示 ─────────────────────────────────────────────────────────────────
if not st.session_state["messages"]:
    st.info("""
👋 **欢迎使用中芯国际企业知识库 Agent！**

本系统基于以下技术构建：
- **RAG（检索增强生成）**：从 9 份中芯国际研报和年报中检索相关信息
- **FAISS 向量数据库**：基于语义相似度的高效文档检索
- **ReAct Agent**：推理 + 行动循环，自主选择合适工具
- **SQLite 财务数据库**：包含 2022-2024 年季度财务结构化数据

**使用前请在左侧输入 OpenAI API Key，然后直接提问即可。**
    """)
