"""多智能体节点定义模块"""
import os
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from src.state import AgentState
from src.tools import estimate_tokens

# Token 阈值：128K * 0.6
TOKEN_THRESHOLD = 76800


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

    # 累加轮次
    state["round_count"] = state.get("round_count", 0) + 1

    # 使用LLM直接分析，不调用外部API
    messages = [
        SystemMessage(content="你是顶级咨询公司分析师，擅长市场洞察和商业分析。"),
        HumanMessage(content=f"""针对创业想法「{idea}」，分析：
1. 市场规模（TAM/SAM/SOM估算）
2. 核心痛点与现有方案缺陷
3. 市场机会
4. 关键风险（2-3点）

限500字，用Markdown格式。""")
    ]

    # 计算输入 tokens
    input_tokens = sum(estimate_tokens(m.content) for m in messages)

    response = llm.invoke(messages)

    # 计算输出 tokens
    output_tokens = estimate_tokens(response.content)

    # 累加 token 计数
    state["token_count"] = state.get("token_count", 0) + input_tokens + output_tokens
    state["market_data"] = {"analysis": response.content}

    return state


def tech_expert(state: AgentState) -> AgentState:
    """
    技术专家节点
    身份：GitHub高星项目作者
    """
    idea = state["startup_idea"]

    # 累加轮次
    state["round_count"] = state.get("round_count", 0) + 1

    # 使用LLM直接分析，不调用外部API
    messages = [
        SystemMessage(content="你是GitHub高星项目作者，精通技术架构和工程实践。"),
        HumanMessage(content=f"""针对创业想法「{idea}」，评估：
1. 技术成熟度（成熟/发展中/新兴）
2. 实现难度与所需资源
3. 技术壁垒与护城河
4. 主要技术风险（2-3点）

限500字，用Markdown格式。""")
    ]

    # 计算输入 tokens
    input_tokens = sum(estimate_tokens(m.content) for m in messages)

    response = llm.invoke(messages)

    # 计算输出 tokens
    output_tokens = estimate_tokens(response.content)

    # 累加 token 计数
    state["token_count"] = state.get("token_count", 0) + input_tokens + output_tokens
    state["tech_data"] = {"analysis": response.content}

    return state


def strategy_supervisor(state: AgentState) -> AgentState:
    """
    战略监督者节点
    身份：硅谷资深产品总监
    """
    # 累加轮次
    state["round_count"] = state.get("round_count", 0) + 1

    # 检查轮次限制
    if state["round_count"] >= 3:
        state["feedback"] = f"⚠️ 已完成{state['round_count']}轮分析，达到轮次上限，生成最终报告。"
        state["next_node"] = "finish"
        return state

    # 检查token阈值
    current_tokens = state.get("token_count", 0)
    if current_tokens >= TOKEN_THRESHOLD:
        state["feedback"] = f"⚠️ Token使用已达{current_tokens}，超过阈值{TOKEN_THRESHOLD}，立即生成报告。"
        state["next_node"] = "finish"
        return state

    idea = state["startup_idea"]
    market_analysis = state.get("market_data", {}).get("analysis", "暂无")
    tech_analysis = state.get("tech_data", {}).get("analysis", "暂无")

    # 使用LLM综合分析
    messages = [
        SystemMessage(content="你是硅谷资深产品总监，擅长战略规划和商业决策。使用SWOT框架进行分析。"),
        HumanMessage(content=f"""创业想法：{idea}
市场分析：{market_analysis}
技术评估：{tech_analysis}

综合以上信息，输出：
1. SWOT分析（各2-3点）
2. 核心建议
3. 不建议启动的情况（如存在）
4. 关键风险与应对

限800字，用Markdown格式。""")
    ]

    # 计算输入 tokens
    input_tokens = sum(estimate_tokens(m.content) for m in messages)

    response = llm.invoke(messages)

    # 计算输出 tokens
    output_tokens = estimate_tokens(response.content)

    # 累加 token 计数
    state["token_count"] = state.get("token_count", 0) + input_tokens + output_tokens
    state["feedback"] = response.content
    state["next_node"] = "finish"

    return state
