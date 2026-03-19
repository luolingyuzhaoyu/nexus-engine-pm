# Nexus Engine PM — AI 多智能体创业验证系统

## 项目简介

Nexus Engine PM 是一个基于 LangGraph 多智能体架构的 AI 创业想法验证平台。用户输入一个创业想法，系统自动调度市场研究员、技术专家、战略监督者三个 AI Agent 协作分析，最终生成一份专业的产品需求文档（PRD）。

核心定位：**让创业者在 30 秒内获得一份专业级的市场验证报告，替代传统咨询公司数周的调研工作。**

---

## 一、系统架构

```
┌─────────────────────────────────────────────────────┐
│                    用户界面层                          │
│         Streamlit Web UI  /  CLI 命令行               │
└──────────────────────┬──────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────┐
│                  LangGraph 编排层                     │
│                                                      │
│   ┌──────────┐    ┌──────────┐    ┌──────────────┐  │
│   │  市场     │───▶│  技术    │───▶│  战略监督者   │  │
│   │  研究员   │    │  专家    │    │  (路由决策)   │  │
│   └──────────┘    └──────────┘    └──────┬───────┘  │
│        ▲                                  │          │
│        │          ┌──────────────┐        │          │
│        └──────────│  反馈循环     │◀───────┘          │
│         continue  │  (最多3轮)   │   finish          │
│                   └──────────────┘        │          │
│                                           ▼          │
│                              ┌──────────────────┐   │
│                              │   报告生成器      │   │
│                              │  (PRD Writer)    │   │
│                              └──────────────────┘   │
└──────────────────────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────┐
│                  外部数据层                            │
│                                                      │
│   ┌──────────┐  ┌───────────┐  ┌────────────────┐   │
│   │ Firecrawl │  │ GitHub    │  │ Product Hunt   │   │
│   │ 网页抓取  │  │ API       │  │ Crunchbase     │   │
│   └──────────┘  └───────────┘  └────────────────┘   │
│                                                      │
│   数据源：36kr · TechCrunch · Product Hunt ·          │
│          Crunchbase · GitHub                         │
└──────────────────────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────┐
│                  基础设施层                            │
│                                                      │
│   ┌──────────┐  ┌───────────┐  ┌────────────────┐   │
│   │ GPT-4o   │  │ tiktoken  │  │ Memory         │   │
│   │ (LLM)    │  │ (Token计算)│  │ Manager(压缩)  │   │
│   └──────────┘  └───────────┘  └────────────────┘   │
└──────────────────────────────────────────────────────┘
```

---

## 二、技术实现详解

### 2.1 多智能体协作（LangGraph）

系统采用 LangGraph 的 StateGraph 构建有向无环图（DAG），四个 Agent 节点按序执行：

| Agent | 角色 | 输入 | 输出 |
|-------|------|------|------|
| market_researcher | 市场研究员 | 创业想法 + Firecrawl 抓取数据 | 市场分析报告（TAM/SAM/SOM、竞品、趋势） |
| tech_expert | 技术专家 | 创业想法 + GitHub 生态数据 | 技术可行性评估（架构、风险、成本） |
| strategy_supervisor | 战略监督者 | 市场 + 技术摘要 | SWOT 分析 + GTM 策略 + 路由决策 |
| report_generator | 报告生成器 | 全部分析结果 | 结构化 PRD 文档 |

**关键设计：条件路由**

战略监督者不仅输出分析，还充当路由器。LLM 判断当前分析是否充分：
- 输出「需要继续调研」→ 回到 market_researcher 重新循环
- 输出「分析完成」→ 进入 report_generator 生成最终报告
- 硬限制：最多 3 轮循环，防止无限递归

```python
# graph.py 条件路由
workflow.add_conditional_edges(
    "supervisor",
    route_after_supervisor,
    {"research": "market_researcher", "report": "report_generator"}
)
```

### 2.2 多数据源聚合

系统从 5 个专业数据源获取真实市场数据，而非依赖通用搜索引擎：

| 数据源 | 数据类型 | 获取方式 |
|--------|----------|----------|
| 36kr | 中文创投资讯、融资动态 | Firecrawl 抓取 |
| TechCrunch | 全球科技行业动态 | Firecrawl 抓取 |
| Product Hunt | 竞品产品信息 | Firecrawl 抓取 |
| Crunchbase | 公司融资数据 | Firecrawl 抓取 |
| GitHub | 开源生态、技术趋势 | REST API |

**降级策略**：任何数据源不可用时，系统自动降级为 LLM 纯推理模式，不会中断流程。

### 2.3 智能记忆管理

解决 LLM 上下文窗口有限的核心问题：

```
消息历史 → 估算 Token 数 → 超过 3000 阈值？
                                  │
                    ┌─────────────┴─────────────┐
                    │ 是                         │ 否
                    ▼                            ▼
            LLM 压缩摘要                     保持原样
            保留最近 2 条消息
            设置 compressed = True
```

- **tiktoken 精确计算**：使用 GPT-4o 的 tokenizer 精确计算 token 数，误差 < 1%
- **动态压缩**：消息历史超过 3000 tokens 时自动触发 LLM 摘要压缩
- **紧急退出**：累计 token 达到 64K（128K 窗口的 50%）时强制生成报告

### 2.4 PRD 输出模板（OpenSpec 四层结构）

参考 OpenSpec 和 Spec-Driven Development 方法论，PRD 采用四层递进结构：

```
一、Proposal（产品提案）
   ├── 产品愿景
   ├── 核心价值主张
   └── 商业模式

二、Specification（产品规格）
   ├── 目标用户画像（2-3 类）
   ├── 市场定位（TAM/SAM/SOM + 竞品差异化）
   ├── 核心功能列表（P0/P1/P2 优先级）
   └── 非功能需求

三、Design（技术设计）
   ├── 技术架构与技术栈
   ├── 数据模型
   └── 技术风险与应对

四、Tasks（执行路线图）
   ├── 阶段 1（0-3 月）：MVP
   ├── 阶段 2（3-6 月）：增长
   ├── 阶段 3（6-12 月）：规模化
   └── KPI 指标
```

### 2.5 Prompt 工程

每个 Agent 都有精心设计的 System Prompt 和 User Prompt：

- **市场研究员**：10 年市场分析师角色，输出 TAM/SAM/SOM、竞品矩阵、PEST 分析
- **技术专家**：全栈架构师角色，输出技术栈推荐、MVP 架构、成本估算
- **战略监督者**：战略顾问角色，输出 SWOT、GTM 策略、关键成功因素
- **报告生成器**：PRD 撰写专家角色，整合所有分析生成结构化文档

---

## 三、技术栈

| 层级 | 技术 | 版本 | 用途 |
|------|------|------|------|
| LLM | GPT-4o | via OpenRouter | 核心推理引擎 |
| 编排 | LangGraph | >=1.1.2 | 多智能体工作流 |
| LLM 接口 | langchain-openai | >=1.1.11 | OpenAI 集成 |
| Token 计算 | tiktoken | latest | 精确 token 计数 |
| 网页抓取 | Firecrawl | >=4.19.0 | 市场数据采集 |
| HTTP 客户端 | httpx | latest | GitHub API 调用 |
| Web UI | Streamlit | >=1.55.0 | 交互界面 |
| 数据验证 | Pydantic | >=2.12.5 | 状态类型定义 |
| 配置管理 | python-dotenv | >=1.2.2 | 环境变量 |

---

## 四、项目文件结构

```
nexus-engine-pm/
├── app.py                 # Streamlit Web 界面（主入口）
├── main.py                # CLI 命令行入口
├── test_real_case.py      # 集成测试脚本
├── pyproject.toml         # 项目配置与依赖
├── .env.example           # 环境变量模板
├── src/
│   ├── __init__.py
│   ├── state.py           # AgentState 全局状态定义
│   ├── agents.py          # 4 个 AI Agent 实现 + Prompt 模板
│   ├── graph.py           # LangGraph 工作流编排
│   ├── tools.py           # 外部 API 工具（Firecrawl/GitHub/tiktoken）
│   └── memory_manager.py  # 动态记忆压缩管理
└── .venv/                 # Python 虚拟环境
```

---

## 五、竞品对比与优势分析

### 5.1 竞品概览

| 产品 | 类型 | 定价 | 核心功能 |
|------|------|------|----------|
| **ChatGPT / Claude** | 通用 AI 对话 | $20/月 | 单轮对话生成商业计划 |
| **Notion AI** | 文档 AI 助手 | $10/月 | 模板填充式文档生成 |
| **Bizplan** | SaaS 商业计划工具 | $29/月 | 模板驱动的商业计划书 |
| **IdeaBuddy** | 创业验证平台 | $15/月 | 引导式问答生成商业模型 |
| **Validately** | 用户研究平台 | $199/月 | 用户访谈和可用性测试 |

### 5.2 Nexus Engine PM 的核心优势

#### 优势 1：多智能体协作 vs 单一 LLM

| 维度 | ChatGPT 单轮对话 | Nexus Engine PM |
|------|------------------|-----------------|
| 分析深度 | 单一视角，泛泛而谈 | 市场 + 技术 + 战略三维交叉验证 |
| 数据来源 | 仅 LLM 训练数据 | 实时抓取 5 个专业数据源 |
| 输出结构 | 随机格式 | OpenSpec 四层标准化 PRD |
| 自我纠错 | 无 | Supervisor 智能反馈循环（最多 3 轮） |

**关键差异**：传统 AI 工具是「一个人回答所有问题」，Nexus Engine PM 是「三个专家讨论后给出结论」。

#### 优势 2：真实数据驱动 vs 幻觉输出

- 从 36kr、TechCrunch、Product Hunt、Crunchbase、GitHub 获取实时数据
- 市场规模估算基于真实融资数据和行业报告，而非 LLM 编造
- 技术可行性评估基于 GitHub 真实开源生态

#### 优势 3：智能资源管理

- **tiktoken 精确计算**：token 消耗精确到个位数，成本可控
- **动态记忆压缩**：自动管理上下文窗口，不会因信息过多导致质量下降
- **Token 安全阈值**：50% 窗口硬限制，确保始终有足够空间生成高质量输出
- 单次完整分析仅消耗约 8,700 tokens（128K 窗口的 6.8%），成本极低

#### 优势 4：专业级 PRD 输出

- 参考 OpenSpec（GitHub 30K+ Stars）的 Spec-Driven Development 方法论
- 四层递进结构：Proposal → Specification → Design → Tasks
- 包含 TAM/SAM/SOM 市场估算、P0/P1/P2 功能优先级、KPI 指标
- 可直接导出 Markdown / TXT，交付给团队或投资人

#### 优势 5：开源可控

- 完全开源，可自部署，数据不经过第三方
- 支持 OpenRouter 代理，可切换任意 LLM（GPT-4o、Claude、Gemini 等）
- 模块化架构，可按需增减 Agent

### 5.3 竞争力矩阵

```
                    高
                     │
        数据真实性    │  ★ Nexus Engine PM
                     │
                     │          ○ Validately
                     │
                     │  ○ IdeaBuddy
                     │                    ○ Bizplan
                     │
                     │      ○ ChatGPT    ○ Notion AI
                    低│
                     └──────────────────────────────
                    低        分析深度          高
```

---

## 六、性能指标

| 指标 | 数值 |
|------|------|
| 单次分析 Token 消耗 | ~8,700 tokens |
| 占 128K 上下文窗口 | 6.8% |
| 分析轮次 | 1-3 轮（智能决策） |
| 端到端响应时间 | 30-60 秒 |
| 数据源数量 | 5 个（36kr/TechCrunch/PH/CB/GitHub） |
| PRD 输出字数 | 1000-1200 字 |
| 记忆压缩阈值 | 3,000 tokens |
| Token 安全上限 | 64,000 tokens（50%窗口） |

---

## 七、快速开始

### 环境要求
- Python >= 3.11
- OpenAI API Key（或 OpenRouter 兼容 Key）

### 安装

```bash
# 克隆项目
git clone https://github.com/luolingyuzhaoyu/nexus-engine-pm.git
cd nexus-engine-pm

# 安装依赖
uv sync

# 配置环境变量
cp .env.example .env
# 编辑 .env 填入你的 API Key
```

### 运行

```bash
# Web 界面
streamlit run app.py

# 命令行
python main.py
```

---

## 八、未来规划

| 阶段 | 时间 | 计划 |
|------|------|------|
| 短期 | 1-2 周 | Agent 并行执行、日志系统、进度条优化 |
| 中期 | 1 个月 | FastAPI 后端解耦、SQLite 历史记录、pytest 测试覆盖 |
| 长期 | 2-3 月 | Finance Agent、用户系统、行业垂直模板、API 开放平台 |
