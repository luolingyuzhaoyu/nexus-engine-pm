"""外部API工具集成模块"""
import os
from typing import List
import tiktoken
from firecrawl import FirecrawlApp
import httpx
from dotenv import load_dotenv

load_dotenv()

# GitHub Token（可选，提升速率限制到 5000 次/小时）
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")

# GPT-4o 的 tokenizer
_encoding = tiktoken.encoding_for_model("gpt-4o")


def estimate_tokens(text: str) -> int:
    """使用 tiktoken 精确计算 GPT-4o 的 token 数量"""
    return len(_encoding.encode(text))


def _firecrawl_scrape(url: str, max_chars: int = 3000) -> str:
    """Firecrawl 通用抓取，返回 markdown 文本"""
    api_key = os.getenv("FIRECRAWL_API_KEY")
    if not api_key:
        return ""
    try:
        app = FirecrawlApp(api_key=api_key)
        result = app.scrape(url, formats=['markdown'])
        return result.get('markdown', '')[:max_chars]
    except Exception:
        return ""


def _search_product_hunt(query: str) -> str:
    """从 Product Hunt 搜索相关产品信息"""
    try:
        with httpx.Client() as client:
            response = client.get(
                f"https://www.producthunt.com/search?q={query}",
                headers={"User-Agent": "Mozilla/5.0"},
                timeout=10.0,
                follow_redirects=True
            )
            if response.status_code == 200:
                return _firecrawl_scrape(
                    f"https://www.producthunt.com/search?q={query}", 2000
                )
    except Exception:
        pass
    return ""


def _search_crunchbase(query: str) -> str:
    """从 Crunchbase 搜索融资和公司数据"""
    return _firecrawl_scrape(
        f"https://www.crunchbase.com/textsearch?q={query}", 2000
    )


def search_market_landscape(query: str) -> str:
    """
    多数据源市场调研：Firecrawl 抓取专业网站 + Product Hunt + Crunchbase

    Args:
        query: 创业想法或关键词

    Returns:
        str: Markdown格式的市场分析数据
    """
    sections: List[str] = []

    # 数据源 1：Firecrawl 抓取 36kr（中文创投媒体）
    kr_data = _firecrawl_scrape(
        f"https://36kr.com/search/articles/{query}", 2000
    )
    if kr_data:
        sections.append(f"### 创投资讯（36kr）\n{kr_data}")

    # 数据源 2：Firecrawl 抓取 TechCrunch
    tc_data = _firecrawl_scrape(
        f"https://techcrunch.com/search/{query}", 2000
    )
    if tc_data:
        sections.append(f"### 行业动态（TechCrunch）\n{tc_data}")

    # 数据源 3：Product Hunt 相关产品
    ph_data = _search_product_hunt(query)
    if ph_data:
        sections.append(f"### 竞品信息（Product Hunt）\n{ph_data}")

    # 数据源 4：Crunchbase 融资数据
    cb_data = _search_crunchbase(query)
    if cb_data:
        sections.append(f"### 融资数据（Crunchbase）\n{cb_data}")

    if not sections:
        return "⚠️ 未获取到市场数据（API Key 未配置或网络异常），将使用 LLM 推理模式"

    combined = "\n\n".join(sections)
    return combined[:5000]


def analyze_github_ecosystem(idea: str) -> str:
    """
    分析GitHub生态系统中的相关开源项目

    Args:
        idea: 创业想法或技术关键词

    Returns:
        str: 格式化的项目信息字符串
    """
    headers = {"Accept": "application/vnd.github.v3+json"}
    if GITHUB_TOKEN:
        headers["Authorization"] = f"token {GITHUB_TOKEN}"

    try:
        with httpx.Client() as client:
            response = client.get(
                "https://api.github.com/search/repositories",
                params={"q": idea, "sort": "stars", "per_page": 5},
                headers=headers,
                timeout=10.0
            )
            response.raise_for_status()
            data = response.json()

            if not data.get("items"):
                return "⚠️ 未找到相关GitHub项目"

            result = []
            for repo in data["items"]:
                result.append(
                    f"- **{repo['full_name']}** ({repo['stargazers_count']}⭐)\n"
                    f"  语言: {repo.get('language', 'Unknown')} | "
                    f"Forks: {repo.get('forks_count', 0)} | "
                    f"更新: {repo['updated_at'][:10]}\n"
                    f"  {repo.get('description', '无描述')}"
                )

            return "\n\n".join(result)
    except httpx.TimeoutException:
        return "⚠️ GitHub API 请求超时"
    except httpx.HTTPStatusError as e:
        return f"⚠️ GitHub API 错误: {e.response.status_code}"
    except Exception as e:
        return f"⚠️ GitHub分析失败: {str(e)[:100]}"
