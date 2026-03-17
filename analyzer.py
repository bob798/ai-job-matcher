"""
analyzer.py — RAG 查询 + Gap 分析

流程：多角度 RAG 检索 JD 内容 → 组合 prompt → Claude API → 缺口清单 + 改写建议
"""

import os
import anthropic
import chromadb


# 多角度查询：从不同维度检索 JD 知识库，覆盖 JD 的各类要求
RAG_QUERIES = [
    "必备技术技能和技术栈",
    "RAG 知识库 向量数据库 检索增强生成",
    "AI Agent 框架 LangChain LlamaIndex ReAct",
    "项目经验要求 从0到1 独立开发",
    "加分项和优先条件",
]


def query_collection(collection: chromadb.Collection, query: str, n_results: int = 4) -> str:
    """
    对 collection 做语义检索，返回格式化的上下文字符串。
    """
    total = collection.count()
    if total == 0:
        return "（知识库为空）"

    results = collection.query(
        query_texts=[query],
        n_results=min(n_results, total),
        include=["documents", "metadatas"],
    )

    docs = results["documents"][0]
    metas = results["metadatas"][0]

    if not docs:
        return "（无相关内容）"

    parts = []
    for doc, meta in zip(docs, metas):
        source = f"[{meta.get('company', '?')} · {meta.get('position', '?')}]"
        parts.append(f"{source}\n{doc}")

    return "\n\n".join(parts)


def build_rag_context(collection: chromadb.Collection) -> str:
    """多角度检索，拼接成完整 RAG 上下文"""
    sections = []
    for query in RAG_QUERIES:
        context = query_collection(collection, query)
        sections.append(f"#### 检索视角：{query}\n\n{context}")
    return "\n\n---\n\n".join(sections)


def analyze_gap(
    resume_text: str,
    collection: chromadb.Collection,
    model: str = "claude-opus-4-6",
) -> dict:
    """
    基于 RAG 检索结果，调用 Claude API 做简历 Gap 分析。

    Args:
        resume_text: 简历全文（Markdown 或纯文本）
        collection: ChromaDB collection（已入库的 JD）
        model: Claude 模型 ID

    Returns:
        dict 包含 analysis（分析正文）和 rag_context（检索原文，用于报告附录）
    """
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise EnvironmentError("请设置环境变量 ANTHROPIC_API_KEY")

    client = anthropic.Anthropic(api_key=api_key)

    print("  → 正在从 JD 知识库多角度检索...")
    rag_context = build_rag_context(collection)

    prompt = f"""你是一位资深 AI 领域招聘专家。
请根据以下 JD 知识库检索结果（RAG 检索），对候选人简历做精准 Gap 分析。

---

## JD 知识库检索结果

{rag_context}

---

## 候选人简历

{resume_text}

---

## 输出要求（严格按 Markdown 格式）

### 1. 匹配优势（简历已有 + JD 要求）
列出 3-5 个匹配点，每条 1 句话说明。

### 2. 技能缺口（JD 要求但简历缺失或薄弱）
按重要性排序，列出 3-5 个缺口，每条包含：
- **缺什么**：具体技能/经验
- **JD 原文**：对应 JD 的要求描述（直接引用）
- **补充建议**：具体到项目或行动（不要说"建议学习"，要说"建议在 ai-job-matcher 中实现 XXX"）

### 3. ATS 关键词补充（10 个）
简历中应加入的技术关键词，每个关键词说明放在哪个经历里最合适。

### 4. 简历改写示例（3 条）
选取简历中3处相关描述，给出改写对比：
- **改写前**：原文
- **改写后**：优化版（突出量化结果 + JD 关键词）

### 5. BOSS直聘打招呼话术
基于简历与 JD 分析，生成 1 条 AI 工程师岗位打招呼话术（50字以内，突出最强匹配点）。"""

    print(f"  → 调用 Claude API（{model}）分析中...")
    response = client.messages.create(
        model=model,
        max_tokens=2500,
        messages=[{"role": "user", "content": prompt}],
    )

    return {
        "analysis": response.content[0].text,
        "rag_context": rag_context,
        "model": model,
        "jd_count": collection.count(),
    }
