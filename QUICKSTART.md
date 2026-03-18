# 🚀 快速开始指南

## 安装步骤

### 1. 安装依赖

```bash
cd nexus-engine-pm
pip install -r requirements.txt
```

或使用 uv（推荐）：
```bash
uv sync
```

### 2. 配置环境变量

复制配置文件：
```bash
cp .env.example .env
```

编辑 `.env` 文件，填入你的 API Keys：
```env
OPENAI_API_KEY=sk-your-key-here
OPENAI_BASE_URL=https://api.openai.com/v1
FIRECRAWL_API_KEY=fc-your-key-here  # 可选
```

### 3. 运行应用

**Web 界面（推荐）：**
```bash
streamlit run app.py
```

**命令行：**
```bash
python main.py
```

## 使用示例

输入创业想法，例如：
- "AI驱动的个性化健身教练应用"
- "面向开发者的代码审查自动化工具"
- "基于区块链的供应链溯源平台"

系统将自动：
1. 🔍 调研市场数据和竞品
2. 💻 分析技术可行性和GitHub生态
3. 🎯 生成SWOT分析和战略建议
4. 📝 输出结构化PRD报告

## 常见问题

**Q: 没有 Firecrawl API Key 怎么办？**
A: 系统会自动降级为纯LLM分析模式，仍可正常使用

**Q: GitHub API 有限制吗？**
A: 未认证请求限制60次/小时，通常足够使用

**Q: Token 消耗多少？**
A: 单次分析约5000-15000 tokens，系统会自动监控
