#!/usr/bin/env python3
"""
去重排序脚本：合并多个搜索结果，去除重复文献并排序
"""

import argparse
import json
import sys


def deduplicate_papers(papers_list):
    """
    去重和排序文献列表

    Args:
        papers_list: 包含多个文献列表的列表，每个元素是一个论文字典列表

    Returns:
        list: 去重排序后的论文列表
    """
    # 合并所有论文
    all_papers = []
    for papers in papers_list:
        all_papers.extend(papers)

    # 使用 paperId 作为去重键（优先），其次使用 title+doi
    seen_paper_ids = set()
    seen_titles = set()
    unique_papers = []

    for paper in all_papers:
        # 优先使用 paperId 去重
        paper_id = paper.get("paperId")
        if paper_id and paper_id in seen_paper_ids:
            continue

        # 其次使用 title+doi 去重
        title = paper.get("title", "").strip().lower()
        doi = paper.get("doi", "").strip().lower()
        title_doi_key = f"{title}|{doi}"

        if title_doi_key in seen_titles:
            continue

        # 标记为已见
        if paper_id:
            seen_paper_ids.add(paper_id)
        seen_titles.add(title_doi_key)

        # 添加到结果
        unique_papers.append(paper)

    # 排序规则：
    # 1. 高相关性标记优先（relevance_mark 字段）
    # 2. 引用次数降序
    # 3. 发表年份降序
    def sort_key(paper):
        # 检查是否有高相关性标记
        relevance_mark = paper.get("relevance_mark", False)
        mark_score = 1 if relevance_mark else 0

        # 引用次数（默认 0）
        citation_count = paper.get("citationCount", 0) or 0

        # 发表年份（默认 1900，使无年份文献排在后面）
        year = paper.get("year") or 1900

        return (-mark_score, -citation_count, -year)

    unique_papers.sort(key=sort_key)

    return unique_papers


def main():
    parser = argparse.ArgumentParser(description="去重和排序文献列表")
    parser.add_argument("--input_file", required=True, help="输入文件路径（JSON 格式）")
    parser.add_argument("--output_file", required=True, help="输出文件路径（JSON 格式）")

    args = parser.parse_args()

    try:
        # 读取输入文件
        with open(args.input_file, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # 提取文献列表
        # 支持两种输入格式：
        # 1. 直接是一个文献列表
        # 2. 包含多个文献列表的字典或列表
        if isinstance(data, list):
            papers_list = [data]
        elif isinstance(data, dict):
            if "papers" in data:
                papers_list = [data["papers"]]
            elif "all_papers" in data:
                papers_list = data["all_papers"]
            else:
                # 假设字典的值都是文献列表
                papers_list = [v for v in data.values() if isinstance(v, list)]
        else:
            print(json.dumps({
                "status": "error",
                "error": "输入文件格式不正确，应为 JSON 列表或字典"
            }, ensure_ascii=False, indent=2))
            sys.exit(1)

        # 去重排序
        unique_papers = deduplicate_papers(papers_list)

        # 输出结果
        result = {
            "status": "success",
            "total": len(unique_papers),
            "papers": unique_papers
        }

        # 写入输出文件
        with open(args.output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)

        # 同时输出到 stdout
        print(json.dumps(result, ensure_ascii=False, indent=2))

    except FileNotFoundError:
        print(json.dumps({
            "status": "error",
            "error": f"文件不存在: {args.input_file}"
        }, ensure_ascii=False, indent=2))
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(json.dumps({
            "status": "error",
            "error": f"JSON 解析失败: {str(e)}"
        }, ensure_ascii=False, indent=2))
        sys.exit(1)
    except Exception as e:
        print(json.dumps({
            "status": "error",
            "error": f"处理失败: {str(e)}"
        }, ensure_ascii=False, indent=2))
        sys.exit(1)


if __name__ == "__main__":
    main()
