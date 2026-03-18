"""动态记忆管理模块"""
from typing import List
from langchain_core.messages import BaseMessage, SystemMessage, HumanMessage
from src.tools import estimate_tokens


def summarize_messages(messages: List[BaseMessage], llm, max_tokens: int = 500) -> str:
    """
    将消息列表总结为简短文本

    Args:
        messages: 消息列表
        llm: LLM实例
        max_tokens: 总结的最大token数

    Returns:
        总结文本
    """
    if not messages:
        return ""

    # 提取消息内容
    content = "\n".join([f"{m.type}: {m.content[:200]}" for m in messages])

    prompt = f"""总结以下对话要点（限200字）：

{content}

提取：关键结论、重要数据、核心观点。"""

    response = llm.invoke([HumanMessage(content=prompt)])
    return response.content[:max_tokens]


def compress_memory(state: dict, llm, token_threshold: int = 3000) -> dict:
    """
    压缩state中的记忆

    当累积token超过阈值时，总结历史消息

    Args:
        state: 当前状态
        llm: LLM实例
        token_threshold: 触发压缩的阈值

    Returns:
        压缩后的状态
    """
    messages = state.get("messages", [])

    if not messages:
        return state

    # 计算当前messages的token数
    total_tokens = sum(estimate_tokens(str(m.content)) for m in messages)

    # 如果超过阈值，进行压缩
    if total_tokens > token_threshold:
        summary = summarize_messages(messages, llm)

        # 保留最近2条消息 + 总结
        state["messages"] = [
            SystemMessage(content=f"历史总结: {summary}"),
            *messages[-2:]  # 保留最近2条
        ]
        state["memory_compressed"] = True

    return state
