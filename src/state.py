"""全局状态定义模块"""
from typing import TypedDict, List


class AgentState(TypedDict):
    """多智能体系统的全局状态"""
    messages: List
    startup_idea: str
    market_data: dict
    tech_data: dict
    feedback: str
    next_node: str
    token_count: int  # 累积token计数
    round_count: int  # 已执行的agent轮次
