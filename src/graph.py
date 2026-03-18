"""LangGraph 多智能体编排图"""
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from langchain_core.messages import HumanMessage
from src.state import AgentState
from src.agents import market_researcher, tech_expert, strategy_supervisor, llm


def report_generator(state: AgentState) -> AgentState:
    """生成最终PRD报告"""
    idea = state["startup_idea"]
    market_analysis = state.get("market_data", {}).get("analysis", "暂无")
    tech_analysis = state.get("tech_data", {}).get("analysis", "暂无")
    feedback = state.get("feedback", "")

    prompt = f"""
基于以下信息，生成结构化PRD：

创业想法：{idea}
市场分析：{market_analysis}
技术分析：{tech_analysis}
战略建议：{feedback}

输出结构：
# 产品需求文档
## 1. 产品概述
## 2. 市场分析
## 3. 技术可行性
## 4. 核心功能
## 5. 风险评估
## 6. 实施建议
"""

    response = llm.invoke([HumanMessage(content=prompt)])
    state["feedback"] = response.content
    return state


def route_after_supervisor(state: AgentState) -> str:
    """路由决策：根据supervisor的判断决定下一步"""
    next_node = state.get("next_node", "finish")
    if next_node == "continue":
        return "research"
    return "report"


def create_graph():
    """构建LangGraph工作流"""
    workflow = StateGraph(AgentState)
    
    # 添加节点
    workflow.add_node("market_researcher", market_researcher)
    workflow.add_node("tech_expert", tech_expert)
    workflow.add_node("supervisor", strategy_supervisor)
    workflow.add_node("report_generator", report_generator)
    
    # 设置入口：并行执行市场和技术调研
    workflow.set_entry_point("market_researcher")
    workflow.add_edge("market_researcher", "tech_expert")
    workflow.add_edge("tech_expert", "supervisor")
    
    # 条件路由：supervisor决策
    workflow.add_conditional_edges(
        "supervisor",
        route_after_supervisor,
        {
            "research": "market_researcher",  # 反馈循环
            "report": "report_generator"
        }
    )
    
    # 结束节点
    workflow.add_edge("report_generator", END)

    # 不使用checkpointer，避免状态累积导致token超限
    return workflow.compile()
