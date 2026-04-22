#!/usr/bin/env python3
"""
知识图谱生成脚本：根据文献列表和引文关系生成可视化图谱
生成 HTML 文件，使用 vis.js 进行交互式可视化
"""

import argparse
import json
import sys


def generate_graph(papers_data, output_file="citation_graph.html", title="Citation Graph"):
    """
    生成引文知识图谱

    Args:
        papers_data: 文献数据，可以是：
                    - 包含 "papers" 字段的字典
                    - 直接是论文列表
                    - 包含多个来源的字典（如 {"seed": [...], "forward": [...], "backward": [...]}）
        output_file: 输出 HTML 文件路径
        title: 图谱标题

    Returns:
        dict: 包含状态和文件路径的字典
    """
    try:
        # 提取论文列表
        if isinstance(papers_data, dict):
            if "papers" in papers_data:
                all_papers = papers_data["papers"]
            else:
                # 假设是多个来源的文献集合
                all_papers = []
                for key, value in papers_data.items():
                    if isinstance(value, list):
                        all_papers.extend(value)
        elif isinstance(papers_data, list):
            all_papers = papers_data
        else:
            return {
                "status": "error",
                "error": "输入数据格式不正确"
            }

        # 构建节点和边
        nodes = []
        edges = []
        paper_id_to_index = {}
        citation_relationships = {}

        # 提取引文关系（如果存在）
        for paper in all_papers:
            paper_id = paper.get("paperId", "")
            if "citations" in paper:
                citation_relationships[paper_id] = paper["citations"]
            if "references" in paper:
                citation_relationships[paper_id] = paper["references"]

        # 为每篇论文创建节点
        for idx, paper in enumerate(all_papers):
            paper_id = paper.get("paperId", "")
            title = paper.get("title", "")[:50] + "..." if len(paper.get("title", "")) > 50 else paper.get("title", "")
            citation_count = paper.get("citationCount", 0) or 0
            year = paper.get("year", 2020) or 2020
            relevance_mark = paper.get("relevance_mark", False)

            # 记录索引
            paper_id_to_index[paper_id] = idx

            # 确定节点颜色
            if relevance_mark:
                color = "#ff6b6b"  # 红色：高相关
            elif citation_count >= 100:
                color = "#4ecdc4"  # 青色：高引用
            else:
                color = "#95e1d3"  # 绿色：普通

            # 确定节点大小（基于引用数）
            size = 20 + min(citation_count / 10, 30)

            nodes.append({
                "id": idx,
                "label": f"{title} ({year})",
                "title": f"{paper.get('title', '')}\nAuthors: {', '.join(paper.get('authors', [])[:2])}\nCitations: {citation_count}",
                "size": size,
                "color": color,
                "font": {"size": 10}
            })

        # 创建边（基于引文关系）
        edge_id = 0
        for paper_id, cited_papers in citation_relationships.items():
            if paper_id in paper_id_to_index:
                from_idx = paper_id_to_index[paper_id]
                for cited_paper in cited_papers:
                    cited_id = cited_paper.get("paperId", "")
                    if cited_id in paper_id_to_index:
                        to_idx = paper_id_to_index[cited_id]
                        edges.append({
                            "id": edge_id,
                            "from": from_idx,
                            "to": to_idx,
                            "arrows": "to",
                            "color": {"color": "#999999", "opacity": 0.5}
                        })
                        edge_id += 1

        # 生成 HTML
        html_content = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <script type="text/javascript" src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>
    <style>
        body {{
            margin: 0;
            padding: 20px;
            font-family: Arial, sans-serif;
            background-color: #f5f5f5;
        }}
        #header {{
            text-align: center;
            margin-bottom: 20px;
        }}
        h1 {{
            color: #333;
        }}
        .legend {{
            display: flex;
            justify-content: center;
            gap: 20px;
            margin-bottom: 20px;
            flex-wrap: wrap;
        }}
        .legend-item {{
            display: flex;
            align-items: center;
            gap: 8px;
            font-size: 14px;
        }}
        .legend-color {{
            width: 16px;
            height: 16px;
            border-radius: 50%;
        }}
        #mynetwork {{
            width: 100%;
            height: 600px;
            border: 1px solid #ccc;
            background-color: white;
            border-radius: 8px;
        }}
        .info {{
            margin-top: 20px;
            text-align: center;
            color: #666;
            font-size: 14px;
        }}
    </style>
</head>
<body>
    <div id="header">
        <h1>{title}</h1>
    </div>

    <div class="legend">
        <div class="legend-item">
            <div class="legend-color" style="background-color: #ff6b6b;"></div>
            <span>高相关文献（★）</span>
        </div>
        <div class="legend-item">
            <div class="legend-color" style="background-color: #4ecdc4;"></div>
            <span>高引用（≥100）</span>
        </div>
        <div class="legend-item">
            <div class="legend-color" style="background-color: #95e1d3;"></div>
            <span>普通文献</span>
        </div>
    </div>

    <div id="mynetwork"></div>

    <div class="info">
        <p>节点大小：引用次数 | 节点颜色：相关性/重要性 | 箭头：引用关系</p>
        <p>提示：鼠标悬停查看详情，拖拽节点调整位置，滚轮缩放</p>
    </div>

    <script type="text/javascript">
        // 节点数据
        var nodes = new vis.DataSet({json.dumps(nodes, ensure_ascii=False)});

        // 边数据
        var edges = new vis.DataSet({json.dumps(edges, ensure_ascii=False)});

        // 容器
        var container = document.getElementById('mynetwork');

        // 数据
        var data = {{
            nodes: nodes,
            edges: edges
        }};

        // 配置
        var options = {{
            nodes: {{
                shape: 'dot',
                borderWidth: 2,
                borderWidthSelected: 3
            }},
            edges: {{
                width: 1,
                smooth: {{
                    type: 'continuous'
                }}
            }},
            physics: {{
                stabilization: false,
                barnesHut: {{
                    gravitationalConstant: -2000,
                    springConstant: 0.04,
                    springLength: 95
                }}
            }},
            interaction: {{
                hover: true,
                tooltipDelay: 200
            }}
        }};

        // 初始化网络
        var network = new vis.Network(container, data, options);
    </script>
</body>
</html>
"""

        # 写入文件
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html_content)

        return {
            "status": "success",
            "output_file": output_file,
            "nodes_count": len(nodes),
            "edges_count": len(edges)
        }

    except Exception as e:
        return {
            "status": "error",
            "error": f"生成失败: {str(e)}"
        }


def main():
    parser = argparse.ArgumentParser(description="生成引文知识图谱")
    parser.add_argument("--input_file", required=True, help="输入文件路径（JSON 格式）")
    parser.add_argument("--output_file", default="citation_graph.html", help="输出 HTML 文件路径（默认：citation_graph.html）")
    parser.add_argument("--title", default="Citation Graph", help="图谱标题")

    args = parser.parse_args()

    try:
        # 读取输入文件
        with open(args.input_file, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # 生成图谱
        result = generate_graph(
            papers_data=data,
            output_file=args.output_file,
            title=args.title
        )

        # 输出结果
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
