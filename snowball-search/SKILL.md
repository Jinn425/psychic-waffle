---
name: snowball-search
description: 基于引文网络的滚雪球文献搜索；当用户需要系统性地搜集某个研究领域的核心文献、追踪相关研究脉络或扩展文献清单时使用
dependency:
  python:
    - requests==2.31.0
---

# 滚雪球文献搜索

## 任务目标
- 本 Skill 用于：通过滚雪球方式系统性搜集相关文献，从种子文献出发，通过引文关系扩展文献网络
- 能力包含：智能检索式生成、多源搜索（Semantic Scholar/arXiv）、引文追溯（前向/后向）、相关性标记、去重排序、知识图谱可视化
- 触发条件：用户输入研究主题、需要系统性文献调研、不知道如何构建检索式、需要可视化文献关系

## 前置准备
- 依赖说明：无需额外凭证，使用开放 API
- API 限制：
  - Semantic Scholar：免费版每分钟约 100 次请求
  - arXiv：免费，无严格限制
  - 建议控制搜索深度

## 操作步骤

### 步骤 1：理解研究主题并生成检索式建议
- **由智能体完成**：根据用户输入的研究主题，生成 3-5 个检索式建议
- 生成策略：
  1. 主题的核心关键词
  2. 主题的学术术语
  3. 主题的英文变体
  4. 相关的子领域术语
- 示例引导词：
  ```
  请根据以下研究主题，生成 3-5 个适合学术搜索的检索式，要求：
  - 检索式应包含核心关键词和学术术语
  - 使用英文检索（更适合国际学术数据库）
  - 每个检索式侧重点略有不同（宽泛/精确/特定角度）
  - 格式为：检索式说明 | 实际查询词

  研究主题：[用户输入的主题]
  ```

### 步骤 2：选择搜索源并执行初始搜索
- 用户从生成的检索式中选择一个
- 选择搜索源：
  - **Semantic Scholar**：覆盖广泛，包含引文数据，适合通用搜索
  - **arXiv**：预印本论文，适合前沿研究（计算机/物理/数学等）

- **Semantic Scholar 搜索**：
  ```bash
  python scripts/search_papers.py --query "machine learning interpretability" --limit 20
  ```
  - `--query`：搜索关键词（必填）
  - `--limit`：返回结果数量，默认 20（可选）
  - `--year_from`：起始年份，如 2015（可选）
  - `--year_to`：结束年份，如 2024（可选）

- **arXiv 搜索**：
  ```bash
  python scripts/search_arxiv.py --query "machine learning interpretability" --limit 20
  ```
  - 参数同 Semantic Scholar
  - 返回数据包含 `categories` 字段（如 `cs.AI`, `cs.LG`）

- **多源搜索（推荐）**：同时使用两个搜索源，提高覆盖率

### 步骤 3：标记最相关文献
- **由智能体完成**：分析返回文献的标题和摘要，标记最相关的文献
- 评分标准：见 [references/relevance-criteria.md](references/relevance-criteria.md)
- 标记方式：在文献字典中添加 `"relevance_mark": true` 字段
- 输出格式：
  ```
  ★ [相关性评分：9/10] 论文标题
    作者 | 期刊 | 年份 | DOI
    摘要要点：...

  [相关性评分：7/10] 论文标题
    ...
  ```

### 步骤 4：引文追溯（滚雪球扩展）
- 针对标记为 `★` 的文献，获取引文关系：
  - **前向引用**（谁引用了这篇文献）：查找后续研究
    ```bash
    python scripts/get_citations.py --paper_id "论文ID" --direction forward --limit 10
    ```
  - **后向引用**（这篇文献引用了谁）：查找基础研究
    ```bash
    python scripts/get_citations.py --paper_id "论文ID" --direction backward --limit 10
    ```
  - `--paper_id`：论文 ID（必填，从搜索结果中获取）
  - `--direction`：`forward` 或 `backward`（必填）
  - `--limit`：返回结果数量，默认 10（可选）

- 注意：arXiv 文献的 `paperId` 格式为 `arxiv:xxxx.xxxxx`

### 步骤 5：迭代扩展（可选）
- 从扩展的文献中提取新关键词，重复步骤 2
- 建议迭代次数：1-2 次（避免过度扩展）

### 步骤 6：去重与排序
- 调用去重脚本合并所有结果：
  ```bash
  python scripts/deduplicate.py --input_file "合并的文献列表.json" --output_file "最终文献清单.json"
  ```
- 排序规则：
  1. 相关性标记优先（`relevance_mark: true` 的文献排前）
  2. 引用次数降序
  3. 发表年份降序

### 步骤 7：生成知识图谱可视化（推荐）
- 调用图谱生成脚本创建交互式引文网络图：
  ```bash
  python scripts/generate_graph.py --input_file "最终文献清单.json" --output_file "citation_graph.html" --title "主题名称文献引文网络"
  ```
- 输出：独立的 HTML 文件，可在浏览器中打开
- 视觉编码：
  - 节点大小：引用次数（越大引用越多）
  - 节点颜色：
    - 红色：高相关文献（`relevance_mark: true`）
    - 青色：高引用文献（≥100）
    - 绿色：普通文献
  - 箭头：引用关系
- 交互功能：
  - 鼠标悬停查看论文详情
  - 拖拽节点调整布局
  - 滚轮缩放图谱

### 步骤 8：生成最终文献清单
- **由智能体完成**：整理文献清单，添加分类说明
- 输出结构：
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

  ## 扩展文献（前向引用）
  ...

  ## 扩展文献（后向引用）
  ...

  ## 可视化图谱
  - 引文网络图：[citation_graph.html](citation_graph.html)
  ```

## 使用示例

### 示例 1：新领域初步调研（单源搜索 + 可视化）
- **场景/输入**：用户刚开始研究"大语言模型的可信度"
- **预期产出**：生成检索式 → Semantic Scholar 搜索 → 标记高相关文献 → 扩展引文 → 生成知识图谱 → 输出文献清单
- **关键要点**：
  - 优先使用 Semantic Scholar（含引文数据）
  - 重点关注高被引和最新发表（近 3-5 年）
  - 生成知识图谱直观展示文献关系

### 示例 2：前沿研究追踪（arXiv 多源搜索）
- **场景/输入**：用户需要追踪"图神经网络"的最新进展
- **预期产出**：同时搜索 Semantic Scholar 和 arXiv → 合并去重 → 标记最新文献 → 输出分类清单
- **关键要点**：
  - arXiv 优先获取预印本（最新研究）
  - Semantic Scholar 补充已发表文献
  - 多源搜索提高覆盖率
  - 按来源分类输出（预印本/已发表）

### 示例 3：从已知文献扩展 + 可视化
- **场景/输入**：用户提供一篇已知论文的标题或 DOI
- **预期产出**：搜索该论文 → 获取引文关系 → 生成知识图谱 → 输出相关文献网络
- **关键要点**：
  - 直接使用已知论文作为种子
  - 同时获取前向和后向引用
  - 生成知识图谱展示研究脉络
  - 优先选择高引用的后续研究

### 示例 4：系统性综述支持（多源 + 可视化）
- **场景/输入**：用户需要为论文撰写"相关工作"部分
- **预期产出**：多轮迭代搜索 → 覆盖主要子领域 → 生成知识图谱 → 输出结构化文献清单
- **关键要点**：
  - 迭代扩展时关注不同子领域关键词
  - 多源搜索确保覆盖完整
  - 按子领域分组输出文献
  - 知识图谱辅助识别研究簇

## 资源索引

- 脚本：见 [scripts/search_papers.py](scripts/search_papers.py)（用途：Semantic Scholar 搜索，参数：query, limit, year_from, year_to）
- 脚本：见 [scripts/search_arxiv.py](scripts/search_arxiv.py)（用途：arXiv 搜索，参数：query, limit, year_from, year_to）
- 脚本：见 [scripts/get_citations.py](scripts/get_citations.py)（用途：获取引文关系，参数：paper_id, direction, limit）
- 脚本：见 [scripts/deduplicate.py](scripts/deduplicate.py)（用途：去重排序，参数：input_file, output_file）
- 脚本：见 [scripts/generate_graph.py](scripts/generate_graph.py)（用途：生成知识图谱，参数：input_file, output_file, title）
- 参考：见 [references/query-guide.md](references/query-guide.md)（何时读取：生成检索式建议时参考）
- 参考：见 [references/relevance-criteria.md](references/relevance-criteria.md)（何时读取：标记相关文献时参考）

## 注意事项

- **API 限制**：Semantic Scholar 有速率限制，避免短时间内大量请求
- **多源搜索**：arXiv 不提供引用数，排序时优先考虑年份和相关性
- **相关性判断**：智能体应基于标题和摘要，而非完整论文
- **扩展深度**：建议控制在 1-2 轮迭代，避免文献过度发散
- **语言偏好**：英文检索通常能获得更多高质量结果
- **结果验证**：建议用户手动核对高标记文献的相关性
- **引文过滤**：前向引用时建议筛选近 5 年的文献，确保时效性
- **知识图谱**：HTML 文件可独立打开，无需服务器支持
- **arXiv ID**：arXiv 论文的 `paperId` 格式为 `arxiv:xxxx.xxxxx`，调用引文脚本时需注意
