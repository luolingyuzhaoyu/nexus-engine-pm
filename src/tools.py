"""外部API工具集成模块"""
import os
from typing import Dict, List
from firecrawl import FirecrawlApp
import httpx
from dotenv import load_dotenv

load_dotenv()


def estimate_tokens(text: str) -> int:
    """
    估算文本的token数量
    简单估算：中文1字符≈1.5tokens，英文1字符≈0.25tokens
    """
    chinese_chars = sum(1 for c in text if '\u4e00' <= c <= '\u9fff')
    other_chars = len(text) - chinese_chars
    return int(chinese_chars * 1.5 + other_chars * 0.25)


def search_market_landscape(query: str) -> str:
    """
    使用Firecrawl抓取市场竞品、融资数据和行业趋势

    Args:
        query: 创业想法或关键词

    Returns:
        str: Markdown格式的市场分析数据
    """
    api_key = os.getenv("FIRECRAWL_API_KEY")
    if not api_key:
        return "⚠️ 未配置FIRECRAWL_API_KEY，使用降级模式（无真实市场数据）"

    try:
        app = FirecrawlApp(api_key=api_key)
        search_url = f"https://www.google.com/search?q={query}+startup+funding+competitors"

        result = app.scrape(
            search_url,
            formats=['markdown']
        )
        markdown_data = result.get('markdown', '未找到相关市场数据')
        # 增加到5000字符获取更多市场信息
        return markdown_data[:5000]
    except Exception as e:
        return f"⚠️ 市场数据抓取失败 ({str(e)[:100]})，使用降级模式"


def analyze_github_ecosystem(idea: str) -> str:
    """
    分析GitHub生态系统中的相关开源项目

    Args:
        idea: 创业想法或技术关键词

    Returns:
        str: 格式化的项目信息字符串
    """
    try:
        with httpx.Client() as client:
            response = client.get(
                "https://api.github.com/search/repositories",
                params={"q": idea, "sort": "stars", "per_page": 5},
                headers={"Accept": "application/vnd.github.v3+json"},
                timeout=10.0
            )
            response.raise_for_status()
            data = response.json()

            if not data.get("items"):
                return "⚠️ 未找到相关GitHub项目"

            result = []
            for repo in data["items"]:
                result.append(f"- **{repo['full_name']}** ({repo['stargazers_count']}⭐)\n"
                            f"  语言: {repo.get('language', 'Unknown')} | "
                            f"更新: {repo['updated_at'][:10]}\n"
                            f"  {repo.get('description', '无描述')}")

            return "\n\n".join(result)
    except httpx.TimeoutException:
        return "⚠️ GitHub API 请求超时"
    except httpx.HTTPStatusError as e:
        return f"⚠️ GitHub API 错误: {e.response.status_code}"
    except Exception as e:
        return f"⚠️ GitHub分析失败: {str(e)[:100]}"
