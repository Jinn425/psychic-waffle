#!/usr/bin/env python3
"""
基础搜索脚本：通过关键词/主题搜索学术论文
使用 Semantic Scholar Graph API
"""

import argparse
import json
import sys


def search_papers(query, limit=20, year_from=None, year_to=None):
    """
    搜索学术论文

    Args:
        query: 搜索关键词
        limit: 返回结果数量
        year_from: 起始年份
        year_to: 结束年份

    Returns:
        dict: 包含论文列表和元数据的字典
    """
    # Semantic Scholar Graph API 端点
    url = "https://api.semanticscholar.org/graph/v1/paper/search"

    # 构建查询参数
    params = {
        "query": query,
        "fields": "paperId,title,abstract,authors,venue,year,citationCount,doi,url",
        "limit": limit
    }

    # 添加年份过滤
    if year_from:
        params["year"] = f"{year_from}-"
    if year_to:
        if year_from:
            params["year"] = f"{year_from}-{year_to}"
        else:
            params["year"] = f"-{year_to}"

    try:
        # 导入 requests（注意：这里使用标准库导入，实际使用时需确保已安装 requests）
        import requests

        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()

        data = response.json()

        # 格式化结果
        papers = []
        for paper in data.get("data", []):
            papers.append({
                "paperId": paper.get("paperId"),
                "title": paper.get("title"),
                "abstract": paper.get("abstract", ""),
                "authors": [author.get("name") for author in paper.get("authors", [])],
                "venue": paper.get("venue", ""),
                "year": paper.get("year"),
                "citationCount": paper.get("citationCount", 0),
                "doi": paper.get("doi", ""),
                "url": paper.get("url", "")
            })

        result = {
            "status": "success",
            "query": query,
            "total": data.get("total", 0),
            "papers": papers
        }

        return result

    except requests.exceptions.RequestException as e:
        return {
            "status": "error",
            "error": f"API 请求失败: {str(e)}"
        }
    except Exception as e:
        return {
            "status": "error",
            "error": f"处理失败: {str(e)}"
        }


def main():
    parser = argparse.ArgumentParser(description="搜索学术论文")
    parser.add_argument("--query", required=True, help="搜索关键词")
    parser.add_argument("--limit", type=int, default=20, help="返回结果数量（默认：20）")
    parser.add_argument("--year_from", type=int, help="起始年份")
    parser.add_argument("--year_to", type=int, help="结束年份")

    args = parser.parse_args()

    # 执行搜索
    result = search_papers(
        query=args.query,
        limit=args.limit,
        year_from=args.year_from,
        year_to=args.year_to
    )

    # 输出结果
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
