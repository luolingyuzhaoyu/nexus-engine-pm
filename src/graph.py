"""LangGraph 多智能体编排图"""
from langgraph.graph import StateGraph, END
from src.state import AgentState
from src.agents import market_researcher, tech_expert, strategy_supervisor, report_generator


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
