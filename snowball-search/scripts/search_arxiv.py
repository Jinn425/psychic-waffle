#!/usr/bin/env python3
"""
arXiv 搜索脚本：通过关键词/主题搜索 arXiv 论文
使用 arXiv API（返回 XML 格式）
"""

import argparse
import json
import sys
import xml.etree.ElementTree as ET
from datetime import datetime


def search_arxiv(query, limit=20, year_from=None, year_to=None):
    """
    搜索 arXiv 论文

    Args:
        query: 搜索关键词
        limit: 返回结果数量
        year_from: 起始年份
        year_to: 结束年份

    Returns:
        dict: 包含论文列表和元数据的字典
    """
    # arXiv API 端点
    url = "http://export.arxiv.org/api/query"

    # 构建查询参数（arXiv 使用特定的查询语法）
    # 将查询转换为 arXiv 的 all 字段搜索
    search_query = f"all:{query}"

    # 添加年份过滤
    if year_from:
        search_query += f" AND submittedDate:[{year_from}0101 TO"
        if year_to:
            search_query += f" {year_to}1231]"
        else:
            search_query += " *]"
    elif year_to:
        search_query += f" AND submittedDate:[* TO {year_to}1231]"

    params = {
        "search_query": search_query,
        "start": 0,
        "max_results": limit
    }

    try:
        import requests

        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()

        # 解析 XML
        root = ET.fromstring(response.text)

        # arXiv API 使用命名空间
        namespaces = {
            'atom': 'http://www.w3.org/2005/Atom',
            'arxiv': 'http://arxiv.org/schemas/atom'
        }

        # 提取论文数据
        papers = []
        entries = root.findall('atom:entry', namespaces)

        for entry in entries:
            try:
                # 提取基本信息
                id_elem = entry.find('atom:id', namespaces)
                if id_elem is None or id_elem.text is None:
                    continue
                arxiv_id = id_elem.text.split('/abs/')[-1]

                title_elem = entry.find('atom:title', namespaces)
                title = title_elem.text.strip().replace('\n', ' ') if title_elem is not None and title_elem.text else ""

                summary_elem = entry.find('atom:summary', namespaces)
                summary = summary_elem.text.strip().replace('\n', ' ') if summary_elem is not None and summary_elem.text else ""

                # 提取作者
                authors = []
                for author in entry.findall('atom:author', namespaces):
                    name_elem = author.find('atom:name', namespaces)
                    if name_elem is not None and name_elem.text:
                        authors.append(name_elem.text)

                # 提取发表日期
                published_elem = entry.find('atom:published', namespaces)
                year = 2020  # 默认年份
                if published_elem is not None and published_elem.text:
                    try:
                        year = datetime.fromisoformat(published_elem.text).year
                    except:
                        pass

                # 提取分类
                categories = []
                for category in entry.findall('atom:category', namespaces):
                    term = category.get('term', '')
                    if term:
                        categories.append(term)

                # 提取主要分类作为 venue
                primary_category = entry.find('arxiv:primary_category', namespaces)
                if primary_category is not None:
                    venue = primary_category.get('term', '')
                elif categories:
                    venue = categories[0]
                else:
                    venue = 'arXiv'

                # 提取 DOI（如果有）
                doi = ""
                for link in entry.findall('atom:link', namespaces):
                    link_title = link.get('title', '')
                    if link_title == 'doi':
                        doi = link.get('href', '').replace('http://dx.doi.org/', '').replace('https://dx.doi.org/', '')
                        break

                papers.append({
                    "paperId": f"arxiv:{arxiv_id}",
                    "title": title,
                    "abstract": summary,
                    "authors": authors,
                    "venue": venue,
                    "year": year,
                    "citationCount": 0,  # arXiv API 不直接提供引用数
                    "doi": doi,
                    "url": f"https://arxiv.org/abs/{arxiv_id}",
                    "categories": categories
                })
            except Exception as e:
                # 跳过解析失败的条目
                continue

        # 提取总结果数（估算）
        total_results_elem = root.find('atom:opensearch:totalResults', namespaces)
        total_results = int(total_results_elem.text) if total_results_elem is not None and total_results_elem.text else len(papers)

        result = {
            "status": "success",
            "query": query,
            "source": "arxiv",
            "total": total_results,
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
    parser = argparse.ArgumentParser(description="搜索 arXiv 论文")
    parser.add_argument("--query", required=True, help="搜索关键词")
    parser.add_argument("--limit", type=int, default=20, help="返回结果数量（默认：20）")
    parser.add_argument("--year_from", type=int, help="起始年份")
    parser.add_argument("--year_to", type=int, help="结束年份")

    args = parser.parse_args()

    # 执行搜索
    result = search_arxiv(
        query=args.query,
        limit=args.limit,
        year_from=args.year_from,
        year_to=args.year_to
    )

    # 输出结果
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
