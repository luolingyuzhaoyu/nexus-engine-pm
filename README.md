# 🚀 Nexus Engine PM

基于 LangGraph 的多智能体市场验证系统

## 功能特性

- 🔍 **市场调研**：自动抓取竞品、融资数据和行业趋势
- 💻 **技术分析**：评估 GitHub 生态和技术护城河
- 🎯 **战略决策**：AI 监督者综合分析并生成 PRD 报告
- 🔄 **反馈循环**：支持迭代优化和深度调研

## 快速开始

### 1. 安装依赖

```bash
uv sync
```

### 2. 配置环境变量

复制 `.env.example` 为 `.env` 并填入 API Keys：

```bash
cp .env.example .env
```

### 3. 运行

**Web 界面（推荐）：**
```bash
streamlit run app.py
```

**命令行：**
```bash
python main.py
```

## 项目结构

```
nexus-engine-pm/
├── src/
│   ├── state.py      # 全局状态定义
│   ├── tools.py      # 外部 API 工具
│   ├── agents.py     # 专家 Agent 节点
│   └── graph.py      # LangGraph 编排
├── app.py            # Streamlit 界面
├── main.py           # CLI 入口
└── .env              # 环境变量配置
```

## 技术栈

- LangGraph - 多智能体编排
- LangChain - LLM 应用框架
- OpenAI GPT-4o - 大语言模型
- Firecrawl - 网页抓取
- Streamlit - Web 界面
