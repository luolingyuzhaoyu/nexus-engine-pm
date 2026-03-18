"""多智能体节点定义模块"""
import os
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from src.state import AgentState
from src.tools import estimate_tokens, search_market_landscape, analyze_github_ecosystem
from src.memory_manager import compress_memory

# Token 阈值：128K * 0.5 = 64K
TOKEN_THRESHOLD = 64000


llm = ChatOpenAI(
    model="gpt-4o",
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL")
)


def market_researcher(state: AgentState) -> AgentState:
    """市场研究专家"""
    idea = state["startup_idea"]
    state["round_count"] = state.get("round_count", 0) + 1

    market_raw = search_market_landscape(idea)[:3000]

    messages = [
        SystemMessage(content="你是市场分析师，擅长商业洞察。"),
        HumanMessage(content=f"""想法：{idea}

数据：{market_raw}

分析：市场规模、用户痛点、竞品、机会、风险。限600字。""")
    ]

    input_tokens = sum(estimate_tokens(m.content) for m in messages)
    response = llm.invoke(messages)
    output_tokens = estimate_tokens(response.content)

    # 保存到messages历史
    state["messages"] = state.get("messages", []) + messages + [response]

    # 动态压缩记忆
    state = compress_memory(state, llm, token_threshold=3000)

    state["token_count"] = state.get("token_count", 0) + input_tokens + output_tokens
    state["market_data"] = {"analysis": response.content[:1000]}
    return state


def tech_expert(state: AgentState) -> AgentState:
    """技术专家"""
    idea = state["startup_idea"]
    state["round_count"] = state.get("round_count", 0) + 1

    github_data = analyze_github_ecosystem(idea)[:2000]

    messages = [
        SystemMessage(content="你是技术专家，精通架构。"),
        HumanMessage(content=f"""想法：{idea}

GitHub：{github_data}

评估：技术成熟度、难度、护城河、风险、架构建议。限600字。""")
    ]

    input_tokens = sum(estimate_tokens(m.content) for m in messages)
    response = llm.invoke(messages)
    output_tokens = estimate_tokens(response.content)

    state["token_count"] = state.get("token_count", 0) + input_tokens + output_tokens
    state["tech_data"] = {"analysis": response.content[:1000]}
    return state


def strategy_supervisor(state: AgentState) -> AgentState:
    """战略监督者 - 带token监控"""
    state["round_count"] = state.get("round_count", 0) + 1
    current_tokens = state.get("token_count", 0)

    # 紧急退出：token达到50%阈值
    if current_tokens >= TOKEN_THRESHOLD:
        state["feedback"] = f"⚠️ Token达{current_tokens}（50%阈值），立即生成报告"
        state["next_node"] = "finish"
        return state

    if state["round_count"] >= 2:
        state["next_node"] = "finish"
        return state

    idea = state["startup_idea"]
    market = state.get("market_data", {}).get("analysis", "")[:800]
    tech = state.get("tech_data", {}).get("analysis", "")[:800]

    messages = [
        SystemMessage(content="你是产品总监。"),
        HumanMessage(content=f"""想法：{idea}
市场：{market}
技术：{tech}

SWOT分析、竞争策略、GTM建议。限800字。""")
    ]

    input_tokens = sum(estimate_tokens(m.content) for m in messages)
    response = llm.invoke(messages)
    output_tokens = estimate_tokens(response.content)

    state["token_count"] = state.get("token_count", 0) + input_tokens + output_tokens
    state["feedback"] = response.content[:1200]
    state["next_node"] = "finish"
    return state
