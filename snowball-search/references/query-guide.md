# 检索式构建指南

## 概览
本文档提供学术检索式的构建方法和最佳实践，帮助智能体生成高质量的检索式建议。

## 核心原则
1. **精确性优先**：使用专业术语而非口语表达
2. **英文检索**：大多数国际学术数据库的英文覆盖率更高
3. **组合策略**：使用 AND/OR/NOT 进行布尔运算
4. **渐进调整**：从宽泛到精确，逐步缩小范围

## 检索式构建方法

### 方法 1：核心关键词法
- 识别研究主题的核心概念
- 将核心概念转化为英文术语
- 使用 AND 连接不同概念
- 示例：
  - 主题：机器学习的可解释性
  - 检索式：`machine learning interpretability` 或 `interpretable machine learning`

### 方法 2：同义词扩展法
- 为每个核心概念列举同义词
- 使用 OR 连接同义词
- 使用 AND 连接不同概念组
- 示例：
  - 主题：大语言模型的安全风险
  - 检索式：`(large language model OR LLM OR transformer) AND (safety OR security OR risk)`

### 方法 3：学术术语法
- 使用领域内的标准术语
- 参考顶级会议/期刊的论文标题
- 示例：
  - 主题：深度学习的泛化能力
  - 检索式：`deep learning generalization` 或 `generalization bound neural network`

### 方法 4：应用场景法
- 关注具体应用场景或问题
- 示例：
  - 主题：自动驾驶中的目标检测
  - 检索式：`object detection autonomous driving` 或 `self-driving vehicle detection`

### 方法 5：方法论导向法
- 聚焦特定方法或技术
- 示例：
  - 主题：注意力机制的改进
  - 检索式：`attention mechanism improvement` 或 `self-attention transformer enhancement`

## 布尔运算规则
- **AND**：同时包含多个关键词（缩小范围）
- **OR**：包含任意一个关键词（扩大范围）
- **NOT**：排除特定关键词（精确范围）
- **引号""**：精确匹配短语
- **通配符\***：词根扩展（如 `learn*` 匹配 learning/learner）

## 检索式优化建议
1. **避免过宽**：`machine learning` 会返回大量结果，应更具体
2. **避免过窄**：`deep learning generalization bound transformer attention` 过于精确
3. **平衡点**：从核心概念出发，逐步添加限定词
4. **测试调整**：先执行一个检索式，根据结果调整

## 常见误区
- ❌ 使用中文检索（英文数据库覆盖率低）
- ❌ 使用口语化表达（"让机器更聪明" → "artificial intelligence"）
- ❌ 关键词过长（整句输入）
- ❌ 忽略同义词（只用 "LLM"，不用 "large language model"）
- ❌ 过度使用 NOT（可能排除相关文献）

## 示例检索式

### 示例 1：自然语言处理
- 主题：情感分析
- 检索式 1：`sentiment analysis`
- 检索式 2：`opinion mining`
- 检索式 3：`emotion detection text`

### 示例 2：计算机视觉
- 主题：图像分割
- 检索式 1：`image segmentation`
- 检索式 2：`semantic segmentation`
- 检索式 3：`instance segmentation`

### 示例 3：强化学习
- 主题：多智能体强化学习
- 检索式 1：`multi-agent reinforcement learning`
- 检索式 2：`MARL`
- 检索式 3：`cooperative multi-agent learning`

### 示例 4：图神经网络
- 主题：图神经网络的应用
- 检索式 1：`graph neural network application`
- 检索式 2：`GNN classification`
- 检索式 3：`graph representation learning`

## 智能体生成检索式的模板
```
根据以下研究主题，生成 3-5 个适合学术搜索的检索式，要求：
- 使用英文检索
- 包含核心关键词和学术术语
- 每个检索式侧重点略有不同（宽泛/精确/特定角度/方法论）
- 格式为：检索式说明 | 实际查询词

研究主题：[用户输入的主题]

输出示例：
1. 宽泛检索（核心概念） | machine learning interpretability
2. 精确检索（具体问题） | interpretable machine learning visualization
3. 方法论导向 | attention mechanism interpretability
4. 应用场景 | model explanation healthcare
```
