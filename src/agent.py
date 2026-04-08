"""
Agent 模块：基于 ReAct 范式构建多工具调用 Agent
ReAct = Reasoning（推理）+ Acting（行动）
思路：Agent 在每一步先"思考"再"行动"，循环执行直到给出最终答案
"""
from typing import List, Optional, Iterator

from langchain.agents import AgentExecutor, create_react_agent
from langchain_openai import ChatOpenAI
from langchain.tools import Tool
from langchain_community.vectorstores import FAISS
from langchain.callbacks.streaming_stdout import StreamingStdOutCallbackHandler

from src.config import CHAT_MODEL, API_KEY, BASE_URL, AGENT_MAX_ITERATIONS, AGENT_VERBOSE
from src.prompts import REACT_PROMPT
from src.tools import make_retrieval_tool, make_sql_tool, make_summarize_tool
from src.document_loader import get_or_build_vectorstore


class KnowledgeAgent:
    """
    企业知识库 Agent，封装了工具加载、Agent 构建和对话逻辑。

    使用方式：
        agent = KnowledgeAgent()
        answer = agent.chat("中芯国际2024年的营收表现如何？")
    """

    def __init__(self):
        self.vectorstore: Optional[FAISS] = None
        self.agent_executor: Optional[AgentExecutor] = None
        self._initialized = False

    def initialize(self):
        """
        懒加载初始化：构建向量库、加载工具、创建 Agent。
        放在 initialize() 而非 __init__ 中，避免应用启动时阻塞。
        """
        if self._initialized:
            return

        # Step 1: 加载或构建 FAISS 向量库
        print("正在初始化知识库...")
        self.vectorstore = get_or_build_vectorstore()

        # Step 2: 构建三个工具
        tools: List[Tool] = [
            make_retrieval_tool(self.vectorstore),
            make_sql_tool(),
            make_summarize_tool(),
        ]

        # Step 3: 初始化 LLM（使用 ChatOpenAI）
        llm = ChatOpenAI(
            model=CHAT_MODEL,
            temperature=0,          # Agent 推理使用确定性模式
            openai_api_key=API_KEY,
            **({"openai_api_base": BASE_URL} if BASE_URL else {}),
        )

        # Step 4: 创建 ReAct Agent
        # create_react_agent 将 LLM、工具列表和提示词组合成可执行的 Agent
        agent = create_react_agent(
            llm=llm,
            tools=tools,
            prompt=REACT_PROMPT,
        )

        # Step 5: 包装为 AgentExecutor
        # AgentExecutor 负责循环执行 "思考 → 行动 → 观察" 直到输出 Final Answer
        self.agent_executor = AgentExecutor(
            agent=agent,
            tools=tools,
            verbose=AGENT_VERBOSE,          # 打印推理过程，便于调试
            max_iterations=AGENT_MAX_ITERATIONS,
            handle_parsing_errors=True,     # 容错：LLM 输出格式不规范时自动重试
            return_intermediate_steps=True, # 返回中间步骤，供前端展示
        )

        self._initialized = True
        print("Agent 初始化完成！")

    def chat(self, question: str) -> dict:
        """
        对话接口：输入问题，返回答案和推理步骤。

        返回格式：
        {
            "answer": str,              # 最终答案
            "steps": list,              # 中间推理步骤列表
            "error": str | None         # 错误信息（如有）
        }
        """
        if not self._initialized:
            self.initialize()

        try:
            result = self.agent_executor.invoke({"input": question})
            return {
                "answer": result.get("output", ""),
                "steps": result.get("intermediate_steps", []),
                "error": None,
            }
        except Exception as e:
            return {
                "answer": "",
                "steps": [],
                "error": f"Agent 执行出错：{str(e)}",
            }

    def format_steps_for_display(self, steps: list) -> list:
        """
        将原始中间步骤格式化为前端可展示的结构。
        每个步骤包含：工具名、工具输入、工具输出。
        """
        formatted = []
        for action, observation in steps:
            formatted.append({
                "tool": action.tool,
                "input": action.tool_input,
                "output": str(observation),
            })
        return formatted
