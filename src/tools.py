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
        return "错误：未配置FIRECRAWL_API_KEY"

    app = FirecrawlApp(api_key=api_key)
    search_url = f"https://www.google.com/search?q={query}+startup+funding+competitors"

    try:
        result = app.scrape(
            search_url,
            formats=['markdown']
        )
        markdown_data = result.get('markdown', '未找到相关市场数据')
        # 限制数据长度，避免超过token限制
        return markdown_data[:5000] if len(markdown_data) > 5000 else markdown_data
    except Exception as e:
        return f"市场数据抓取失败: {str(e)}"


def analyze_github_ecosystem(idea: str) -> Dict[str, List[Dict]]:
    """
    分析GitHub生态系统中的相关开源项目

    Args:
        idea: 创业想法或技术关键词

    Returns:
        Dict: 包含项目列表的字典，每个项目含stars、活跃度、技术栈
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

            projects = []
            for repo in data.get("items", []):
                projects.append({
                    "name": repo["full_name"],
                    "stars": repo["stargazers_count"],
                    "language": repo.get("language", "Unknown"),
                    "updated_at": repo["updated_at"],
                    "description": repo.get("description", "")
                })

            return {"projects": projects}
    except Exception as e:
        return {"error": str(e), "projects": []}
