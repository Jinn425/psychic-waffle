#!/usr/bin/env python3
"""
引文追溯脚本：获取论文的引用关系（前向/后向）
使用 Semantic Scholar Graph API
"""

import argparse
import json
import sys


def get_citations(paper_id, direction="forward", limit=10):
    """
    获取论文的引用关系

    Args:
        paper_id: Semantic Scholar 论文 ID
        direction: 引用方向，"forward"（前向引用）或 "backward"（后向引用）
        limit: 返回结果数量

    Returns:
        dict: 包含引用论文列表和元数据的字典
    """
    # Semantic Scholar Graph API 端点
    if direction == "forward":
        url = f"https://api.semanticscholar.org/graph/v1/paper/{paper_id}/citations"
    elif direction == "backward":
        url = f"https://api.semanticscholar.org/graph/v1/paper/{paper_id}/references"
    else:
        return {
            "status": "error",
            "error": f"无效的引用方向: {direction}，必须是 'forward' 或 'backward'"
        }

    # 构建查询参数
    params = {
        "fields": "paperId,title,abstract,authors,venue,year,citationCount,doi,url,context",
        "limit": limit
    }

    try:
        # 导入 requests
        import requests

        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()

        data = response.json()

        # 格式化结果
        papers = []
        if direction == "forward":
            # 前向引用：citations 数据结构
            for item in data.get("data", []):
                citing_paper = item.get("citingPaper", {})
                if citing_paper:
                    papers.append({
                        "paperId": citing_paper.get("paperId"),
                        "title": citing_paper.get("title"),
                        "abstract": citing_paper.get("abstract", ""),
                        "authors": [author.get("name") for author in citing_paper.get("authors", [])],
                        "venue": citing_paper.get("venue", ""),
                        "year": citing_paper.get("year"),
                        "citationCount": citing_paper.get("citationCount", 0),
                        "doi": citing_paper.get("doi", ""),
                        "url": citing_paper.get("url", ""),
                        "context": item.get("context", "")  # 引用上下文
                    })
        else:
            # 后向引用：references 数据结构
            for item in data.get("data", []):
                cited_paper = item.get("citedPaper", {})
                if cited_paper:
                    papers.append({
                        "paperId": cited_paper.get("paperId"),
                        "title": cited_paper.get("title"),
                        "abstract": cited_paper.get("abstract", ""),
                        "authors": [author.get("name") for author in cited_paper.get("authors", [])],
                        "venue": cited_paper.get("venue", ""),
                        "year": cited_paper.get("year"),
                        "citationCount": cited_paper.get("citationCount", 0),
                        "doi": cited_paper.get("doi", ""),
                        "url": cited_paper.get("url", ""),
                        "context": item.get("context", "")  # 引用上下文
                    })

        result = {
            "status": "success",
            "paper_id": paper_id,
            "direction": direction,
            "total": len(papers),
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
    parser = argparse.ArgumentParser(description="获取论文的引用关系")
    parser.add_argument("--paper_id", required=True, help="Semantic Scholar 论文 ID")
    parser.add_argument("--direction", required=True, choices=["forward", "backward"],
                       help="引用方向：forward（前向引用）或 backward（后向引用）")
    parser.add_argument("--limit", type=int, default=10, help="返回结果数量（默认：10）")

    args = parser.parse_args()

    # 获取引用关系
    result = get_citations(
        paper_id=args.paper_id,
        direction=args.direction,
        limit=args.limit
    )

    # 输出结果
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
