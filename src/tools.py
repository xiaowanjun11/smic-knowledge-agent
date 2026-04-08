"""
工具模块：为 ReAct Agent 提供三类核心工具
1. knowledge_retrieval  - RAG 语义检索（查研报 PDF）
2. sql_query            - 自然语言转 SQL（查财务数据库）
3. text_summarize       - 文本摘要（总结长段内容）
"""
from typing import Optional
import sqlite3
import pandas as pd

from langchain.tools import Tool
from langchain_openai import ChatOpenAI
from langchain_community.vectorstores import FAISS
from langchain.chains.llm import LLMChain

from src.config import CHAT_MODEL, API_KEY, BASE_URL, TOP_K, DB_PATH
from src.prompts import SQL_GENERATION_PROMPT, SUMMARIZE_PROMPT


# ── 工具 1：知识检索（RAG） ────────────────────────────────────────────────────

def make_retrieval_tool(vectorstore: FAISS) -> Tool:
    """
    基于 FAISS 向量库的语义检索工具。
    输入：自然语言查询
    输出：最相关的 TOP_K 个文档片段，附带来源文件名
    """
    def retrieve(query: str) -> str:
        # similarity_search 计算 query 向量与库中所有向量的余弦相似度，返回最近邻
        docs = vectorstore.similarity_search(query, k=TOP_K)

        if not docs:
            return "知识库中未找到相关内容。"

        results = []
        for i, doc in enumerate(docs, 1):
            source = doc.metadata.get("source_file", "未知来源")
            page = doc.metadata.get("page", "?")
            content = doc.page_content.strip()
            results.append(f"【片段 {i}】来源：{source}（第 {page} 页）\n{content}")

        return "\n\n---\n\n".join(results)

    return Tool(
        name="knowledge_retrieval",
        func=retrieve,
        description=(
            "从中芯国际研究报告和年报中检索相关信息。"
            "适用于：公司业务介绍、技术工艺、市场分析、分析师观点等问题。"
            "输入：一个具体的中文查询短语，例如'中芯国际2024年营收'。"
        ),
    )


# ── 工具 2：SQL 数据查询 ───────────────────────────────────────────────────────

def _get_db_schema() -> str:
    """读取数据库所有表的 CREATE TABLE 语句，作为 LLM 上下文"""
    conn = sqlite3.connect(str(DB_PATH))
    cursor = conn.cursor()
    cursor.execute("SELECT sql FROM sqlite_master WHERE type='table'")
    schema_rows = cursor.fetchall()
    conn.close()
    return "\n\n".join(row[0] for row in schema_rows if row[0])


def make_sql_tool() -> Tool:
    """
    自然语言转 SQL 工具。
    流程：自然语言 → LLM 生成 SQL → SQLite 执行 → 返回表格结果
    """
    llm = ChatOpenAI(
        model=CHAT_MODEL,
        temperature=0,          # SQL 生成不需要创造性，设为 0 保证确定性
        openai_api_key=API_KEY,
        **({"openai_api_base": BASE_URL} if BASE_URL else {})
    )
    sql_chain = LLMChain(llm=llm, prompt=SQL_GENERATION_PROMPT)

    def query_database(question: str) -> str:
        # Step 1: 让 LLM 根据表结构生成 SQL
        schema = _get_db_schema()
        sql = sql_chain.run(schema=schema, question=question).strip()

        # 清理 LLM 可能返回的 Markdown 代码块格式
        sql = sql.replace("```sql", "").replace("```", "").strip()

        # Step 2: 执行 SQL
        try:
            conn = sqlite3.connect(str(DB_PATH))
            df = pd.read_sql_query(sql, conn)
            conn.close()

            if df.empty:
                return f"查询执行成功但无结果。\n执行的 SQL：{sql}"

            # 格式化为 Markdown 表格，便于展示
            result_str = df.to_markdown(index=False)
            return f"查询结果：\n{result_str}\n\n执行的 SQL：\n```sql\n{sql}\n```"

        except Exception as e:
            return f"SQL 执行失败：{e}\n尝试执行的 SQL：{sql}"

    return Tool(
        name="sql_query",
        func=query_database,
        description=(
            "查询中芯国际结构化财务数据库，获取精确数字。"
            "适用于：季度营收、毛利率、产能利用率、各工艺节点占比、区域收入分布等数据查询。"
            "输入：一个完整的中文问题，例如'2024年各季度的毛利率是多少？'"
        ),
    )


# ── 工具 3：文本总结 ──────────────────────────────────────────────────────────

def make_summarize_tool() -> Tool:
    """
    文本摘要工具，使用 LLM 对长文本进行结构化总结。
    适用于：用户提供的长段文字，或需要提炼多条检索结果的场景。
    """
    llm = ChatOpenAI(
        model=CHAT_MODEL,
        temperature=0.3,        # 摘要允许适度发挥，设置小幅随机性
        openai_api_key=API_KEY,
        **({"openai_api_base": BASE_URL} if BASE_URL else {})
    )
    summarize_chain = LLMChain(llm=llm, prompt=SUMMARIZE_PROMPT)

    def summarize(text: str) -> str:
        if len(text) < 200:
            return f"文本较短，无需总结：{text}"
        return summarize_chain.run(text=text)

    return Tool(
        name="text_summarize",
        func=summarize,
        description=(
            "对较长的文本内容进行专业摘要和要点提取。"
            "适用于：需要总结多段研报内容，或对检索结果进行二次提炼的场景。"
            "输入：需要总结的原始文本。"
        ),
    )
