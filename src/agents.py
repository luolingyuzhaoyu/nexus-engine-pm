"""多智能体节点定义模块"""
import os
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from src.state import AgentState
from src.tools import search_market_landscape, analyze_github_ecosystem


# 初始化OpenAI模型
llm = ChatOpenAI(
    model="gpt-4o",
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL")
)


def market_researcher(state: AgentState) -> AgentState:
    """
    市场研究专家节点
    身份：顶级咨询公司分析师
    """
    idea = state["startup_idea"]

    # 使用LLM直接分析，不调用外部API
    messages = [
        SystemMessage(content="你是顶级咨询公司分析师。"),
        HumanMessage(content=f"针对创业想法「{idea}」，简要分析：1.市场痛点 2.现有方案缺陷 3.市场机会。限200字内。")
    ]

    response = llm.invoke(messages)

    state["market_data"] = {"analysis": response.content}

    return state


def tech_expert(state: AgentState) -> AgentState:
    """
    技术专家节点
    身份：GitHub高星项目作者
    """
    idea = state["startup_idea"]

    # 使用LLM直接分析，不调用外部API
    messages = [
        SystemMessage(content="你是GitHub高星项目作者。"),
        HumanMessage(content=f"针对创业想法「{idea}」，简要评估：1.技术成熟度 2.实现难度 3.技术壁垒。限200字内。")
    ]

    response = llm.invoke(messages)

    state["tech_data"] = {"analysis": response.content}

    return state


def strategy_supervisor(state: AgentState) -> AgentState:
    """
    战略监督者节点
    身份：硅谷资深产品总监
    """
    idea = state["startup_idea"]
    market_analysis = state.get("market_data", {}).get("analysis", "暂无")
    tech_analysis = state.get("tech_data", {}).get("analysis", "暂无")

    # 使用LLM综合分析
    messages = [
        SystemMessage(content="你是硅谷资深产品总监。"),
        HumanMessage(content=f"创业想法：{idea}\n市场：{market_analysis}\n技术：{tech_analysis}\n\n给出最终建议并输出FINISH。限300字。")
    ]

    response = llm.invoke(messages)

    state["feedback"] = response.content
    state["next_node"] = "finish"

    return state
