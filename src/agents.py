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

# --- Prompt 模板 ---

MARKET_SYSTEM_PROMPT = """你是一位拥有10年经验的顶级市场分析师，曾服务于麦肯锡和贝恩咨询。
你擅长从有限的数据中提炼关键商业洞察，善于识别市场机会和潜在风险。
你的分析风格：数据驱动、结论明确、逻辑严谨。"""

MARKET_USER_TEMPLATE = """请对以下创业想法进行市场分析：

【创业想法】{idea}

【参考市场数据】
{market_raw}

请按以下框架输出分析（限600字）：
1. 市场规模：TAM/SAM/SOM 估算
2. 目标用户：核心用户画像与痛点
3. 竞品格局：主要竞品及其优劣势
4. 市场机会：差异化切入点
5. 关键风险：进入壁垒与潜在威胁"""

TECH_SYSTEM_PROMPT = """你是一位资深技术架构师，拥有丰富的开源项目经验和技术选型能力。
你擅长评估技术方案的可行性、成熟度和长期维护成本。
你的分析风格：务实、关注落地性、重视技术护城河。"""

TECH_USER_TEMPLATE = """请对以下创业想法进行技术可行性评估：

【创业想法】{idea}

【GitHub 生态数据】
{github_data}

请按以下框架输出评估（限600字）：
1. 技术成熟度：相关开源方案的活跃度和可用性
2. 实现难度：核心技术挑战和预估开发周期
3. 技术护城河：可构建的技术壁垒
4. 技术风险：关键技术依赖和潜在瓶颈
5. 架构建议：推荐的技术栈和架构方向"""

SUPERVISOR_SYSTEM_PROMPT = """你是一位经验丰富的产品总监，擅长综合市场和技术信息做出战略决策。
你善于进行 SWOT 分析，能够制定清晰的产品策略和 Go-to-Market 方案。
你的决策风格：全局视角、务实可行、关注 ROI。"""

SUPERVISOR_USER_TEMPLATE = """请综合以下信息，对创业想法进行战略评估：

【创业想法】{idea}

【市场分析摘要】
{market}

【技术评估摘要】
{tech}

请按以下框架输出（限800字）：
1. SWOT 分析：优势、劣势、机会、威胁各列 2-3 点
2. 竞争策略：核心差异化定位
3. GTM 策略：目标用户获取路径和早期增长方案
4. 关键成功因素：决定成败的 3 个核心要素"""

REPORT_SYSTEM_PROMPT = """你是一位资深产品需求文档撰写专家，熟悉 OpenSpec 和 Spec-Driven Development 方法论。
你擅长将分散的分析信息整合为结构清晰、逻辑严密、可执行的 PRD 文档。
你的文档风格：分层递进（Proposal → Specification → Design → Tasks），每层信息密度递增。
输出格式要求：使用 Markdown，层次分明，重点突出，数据支撑结论。"""

REPORT_USER_TEMPLATE = """请基于以下分析结果，生成一份专业的产品需求文档（PRD）：

【创业想法】{idea}

【市场分析】
{market}

【技术评估】
{tech}

【战略建议】
{strategy}

请严格按以下四层结构输出 PRD（限1200字）：

## 一、Proposal（产品提案）
- 产品愿景：一句话定义产品
- 核心价值主张：解决什么问题、为谁解决、如何解决
- 商业模式：盈利方式概述

## 二、Specification（产品规格）
- 目标用户画像：2-3 类核心用户及其痛点
- 市场定位：TAM/SAM/SOM 估算 + 竞品差异化
- 核心功能列表：按 P0/P1/P2 优先级排列的 MVP 功能
- 非功能需求：性能、安全、合规要求

## 三、Design（技术设计）
- 技术架构：推荐技术栈和系统架构概述
- 数据模型：核心数据实体和关系
- 技术风险：关键技术挑战和应对策略

## 四、Tasks（执行路线图）
- 阶段 1（0-3 月）：MVP 核心功能
- 阶段 2（3-6 月）：功能完善和用户增长
- 阶段 3（6-12 月）：规模化和商业化
- 关键里程碑和成功指标（KPI）"""


def market_researcher(state: AgentState) -> AgentState:
    """市场研究专家"""
    idea = state["startup_idea"]

    market_raw = search_market_landscape(idea)[:3000]

    messages = [
        SystemMessage(content=MARKET_SYSTEM_PROMPT),
        HumanMessage(content=MARKET_USER_TEMPLATE.format(idea=idea, market_raw=market_raw))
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

    github_data = analyze_github_ecosystem(idea)[:2000]

    messages = [
        SystemMessage(content=TECH_SYSTEM_PROMPT),
        HumanMessage(content=TECH_USER_TEMPLATE.format(idea=idea, github_data=github_data))
    ]

    input_tokens = sum(estimate_tokens(m.content) for m in messages)
    response = llm.invoke(messages)
    output_tokens = estimate_tokens(response.content)

    # 保存到messages历史 (#3 修复：tech_expert 也做记忆管理)
    state["messages"] = state.get("messages", []) + messages + [response]
    state = compress_memory(state, llm, token_threshold=3000)

    state["token_count"] = state.get("token_count", 0) + input_tokens + output_tokens
    state["tech_data"] = {"analysis": response.content[:1000]}
    return state


def strategy_supervisor(state: AgentState) -> AgentState:
    """战略监督者 - 带token监控和智能决策"""
    state["round_count"] = state.get("round_count", 0) + 1
    current_tokens = state.get("token_count", 0)

    # 紧急退出：token达到50%阈值
    if current_tokens >= TOKEN_THRESHOLD:
        state["feedback"] = f"⚠️ Token达{current_tokens}（50%阈值），立即生成报告"
        state["next_node"] = "finish"
        return state

    # 硬限制：最多 3 轮完整循环
    if state["round_count"] >= 3:
        state["next_node"] = "finish"
        return state

    idea = state["startup_idea"]
    market = state.get("market_data", {}).get("analysis", "")[:800]
    tech = state.get("tech_data", {}).get("analysis", "")[:800]

    supervisor_extra = '\n\n最后请回答：当前分析是否足够全面？如果某个维度数据不足需要补充调研，请在最后一行写「需要继续调研」；如果已经足够，请在最后一行写「分析完成」。'

    messages = [
        SystemMessage(content=SUPERVISOR_SYSTEM_PROMPT),
        HumanMessage(content=SUPERVISOR_USER_TEMPLATE.format(idea=idea, market=market, tech=tech) + supervisor_extra)
    ]

    input_tokens = sum(estimate_tokens(m.content) for m in messages)
    response = llm.invoke(messages)
    output_tokens = estimate_tokens(response.content)

    state["token_count"] = state.get("token_count", 0) + input_tokens + output_tokens
    state["feedback"] = response.content[:1200]

    # 智能决策：根据 LLM 判断是否需要继续
    if "需要继续调研" in response.content:
        state["next_node"] = "continue"
    else:
        state["next_node"] = "finish"
    return state


def report_generator(state: AgentState) -> AgentState:
    """生成最终PRD报告（#12 从 graph.py 移入）"""
    idea = state["startup_idea"]
    market = state.get("market_data", {}).get("analysis", "")[:800]
    tech = state.get("tech_data", {}).get("analysis", "")[:800]
    strategy = state.get("feedback", "")[:800]

    messages = [
        SystemMessage(content=REPORT_SYSTEM_PROMPT),
        HumanMessage(content=REPORT_USER_TEMPLATE.format(
            idea=idea, market=market, tech=tech, strategy=strategy
        ))
    ]

    input_tokens = sum(estimate_tokens(m.content) for m in messages)
    response = llm.invoke(messages)
    output_tokens = estimate_tokens(response.content)

    state["token_count"] = state.get("token_count", 0) + input_tokens + output_tokens
    state["feedback"] = response.content
    return state
