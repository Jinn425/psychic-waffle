# Snowball Search - 滚雪球文献搜索 Skill

基于引文网络的滚雪球文献搜索工具，支持系统性搜集研究领域的核心文献、追踪研究脉络。

## 功能特性

### 核心功能
- **智能检索式生成**：根据研究主题自动生成多个检索式建议
- **多源搜索**：支持 Semantic Scholar 和 arXiv 两个搜索源
- **滚雪球扩展**：通过前向引用（谁引用了它）和后向引用（它引用了谁）扩展文献网络
- **相关性标记**：AI 驱动的文献相关性分析和标记
- **知识图谱可视化**：生成交互式引文网络图谱
- **去重排序**：自动去重并按相关性、引用数、年份排序

### 适用场景
- 新领域初步调研
- 从已知文献扩展研究网络
- 系统性综述支持
- 前沿研究追踪（预印本）
- 追踪相关研究脉络

## 安装

### 环境要求
- Python 3.7+
- requests 库

### 安装依赖
```bash
pip install -r requirements.txt
```

## 使用方法

### 1. 基础搜索

#### Semantic Scholar 搜索
```bash
python snowball-search/scripts/search_papers.py --query "machine learning interpretability" --limit 20
```

#### arXiv 搜索
```bash
python snowball-search/scripts/search_arxiv.py --query "machine learning interpretability" --limit 20
```

### 2. 引文追溯

```bash
# 前向引用（谁引用了这篇文献）
python snowball-search/scripts/get_citations.py --paper_id "论文ID" --direction forward --limit 10

# 后向引用（这篇文献引用了谁）
python snowball-search/scripts/get_citations.py --paper_id "论文ID" --direction backward --limit 10
```

### 3. 去重排序
```bash
python snowball-search/scripts/deduplicate.py --input_file "合并的文献列表.json" --output_file "最终文献清单.json"
```

### 4. 生成知识图谱
```bash
python snowball-search/scripts/generate_graph.py --input_file "最终文献清单.json" --output_file "citation_graph.html" --title "主题名称文献引文网络"
```

生成后的 `citation_graph.html` 可在浏览器中打开，支持交互式操作（拖拽、缩放、悬停查看详情）。

## 完整工作流程

1. **输入研究主题** → 智能体生成检索式建议
2. **选择检索式** → 执行搜索获取种子文献
3. **分析相关性** → 标记最相关文献（★）
4. **引文扩展** → 获取高相关文献的引用关系
5. **迭代搜索** → 从扩展文献中提取新关键词，重复搜索
6. **去重排序** → 合并所有结果并排序
7. **生成图谱** → 创建知识图谱可视化
8. **输出清单** → 整理结构化文献清单

## 脚本说明

| 脚本 | 功能 | 主要参数 |
|------|------|---------|
| `search_papers.py` | Semantic Scholar 搜索 | `--query`, `--limit`, `--year_from`, `--year_to` |
| `search_arxiv.py` | arXiv 搜索 | `--query`, `--limit`, `--year_from`, `--year_to` |
| `get_citations.py` | 引文追溯 | `--paper_id`, `--direction`, `--limit` |
| `deduplicate.py` | 去重排序 | `--input_file`, `--output_file` |
| `generate_graph.py` | 知识图谱生成 | `--input_file`, `--output_file`, `--title` |

## 输出格式

### 文献清单（Markdown）
```markdown
# [研究主题] 文献清单

## 核心文献（★ 高相关性）
1. **论文标题**
   - 作者：...
   - 期刊/会议：...
   - 年份：...
   - 引用数：...
   - DOI：...
   - 摘要要点：...
```

### 知识图谱（HTML）
- 节点大小：引用次数
- 节点颜色：红色（高相关）、青色（高引用）、绿色（普通）
- 交互功能：悬停查看详情、拖拽调整布局、滚轮缩放

## API 限制

- **Semantic Scholar**：免费版每分钟约 100 次请求
- **arXiv**：免费，无严格限制

建议控制搜索深度，避免触发速率限制。

## 目录结构

```
.
├── README.md                # 项目说明
├── requirements.txt         # Python 依赖
├── LICENSE                  # MIT 许可证
└── snowball-search/
    ├── SKILL.md                 # 入口与指南
    ├── scripts/                 # 可执行脚本
    │   ├── search_papers.py     # Semantic Scholar 搜索
    │   ├── search_arxiv.py      # arXiv 搜索
    │   ├── get_citations.py     # 引文追溯
    │   ├── deduplicate.py       # 去重排序
    │   └── generate_graph.py    # 知识图谱生成
    └── references/              # 参考文档
        ├── query-guide.md       # 检索式构建指南
        └── relevance-criteria.md # 相关性评分标准
```

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！

## 联系方式

如有问题或建议，请通过 GitHub Issues 联系。

## 致谢

- [Semantic Scholar API](https://www.semanticscholar.org/product/api)
- [arXiv API](https://info.arxiv.org/help/api)
- [vis.js](https://visjs.org/) - 网络可视化库
