"""LangGraph 多智能体编排图"""
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from langchain_core.messages import HumanMessage
from src.state import AgentState
from src.agents import market_researcher, tech_expert, strategy_supervisor, llm


def report_generator(state: AgentState) -> AgentState:
    """生成最终PRD报告"""
    from src.tools import estimate_tokens

    idea = state["startup_idea"]
    market = state.get("market_data", {}).get("analysis", "")[:800]
    tech = state.get("tech_data", {}).get("analysis", "")[:800]
    strategy = state.get("feedback", "")[:800]

    prompt = f"""想法：{idea}
市场：{market}
技术：{tech}
战略：{strategy}

生成PRD：概述、市场、技术、功能、风险、路线图。限1000字。"""

    input_tokens = estimate_tokens(prompt)
    response = llm.invoke([HumanMessage(content=prompt)])
    output_tokens = estimate_tokens(response.content)

    state["token_count"] = state.get("token_count", 0) + input_tokens + output_tokens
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
