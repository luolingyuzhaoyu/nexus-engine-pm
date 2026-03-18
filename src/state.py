"""全局状态定义模块"""
from typing import TypedDict, List
from langchain_core.messages import BaseMessage


class AgentState(TypedDict):
    """多智能体系统的全局状态"""
    messages: List[BaseMessage]  # 对话历史（会动态压缩）
    startup_idea: str
    market_data: dict
    tech_data: dict
    feedback: str
    next_node: str
    round_count: int
    token_count: int
    memory_compressed: bool  # 标记是否已压缩
