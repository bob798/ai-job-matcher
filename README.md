# ai-job-matcher

**AI 岗位专向简历 Gap 分析工具** — 用 RAG 分析真实 JD，找准简历与目标岗位的差距。

不是通用简历美化工具，而是基于真实 JD 数据的精准 Gap 分析：
爬取 JD → ChromaDB 向量化 → RAG 多角度检索 → Claude API Gap 分析 → 输出改写建议。

---

## 架构

```
┌─────────────────────────────────────────────────────┐
│              ai-job-matcher                          │
├────────────────┬────────────────────────────────────┤
│  数据层         │  JD 采集                            │
│                │  ├─ 手动粘贴（MVP）                  │
│                │  ├─ Jina Reader API 批量抓取         │
│                │  └─ URL 列表文件批量处理              │
├────────────────┼────────────────────────────────────┤
│  向量化层       │  ChromaDB RAG 知识库                 │
│                │  ├─ 段落分块 + metadata 标注          │
│                │  ├─ 本地向量化（all-MiniLM-L6-v2）    │
│                │  └─ 持久化（第二次运行免重建）          │
├────────────────┼────────────────────────────────────┤
│  分析层         │  多角度 RAG 检索 + Claude API        │
│                │  ├─ 5 个检索视角覆盖 JD 全维度        │
│                │  └─ Gap 分析 + 改写建议 + 话术生成    │
├────────────────┼────────────────────────────────────┤
│  输出层         │  Markdown 报告                       │
│                │  ├─ 匹配优势 / 技能缺口 / ATS 关键词  │
│                │  ├─ 3 条改写示例（改写前/后对比）      │
│                │  └─ BOSS直聘打招呼话术                │
└────────────────┴────────────────────────────────────┘
```

## 技术栈

| 组件 | 技术 | 说明 |
|------|------|------|
| 向量数据库 | ChromaDB | 本地持久化，第二次运行无需重建 |
| Embedding | all-MiniLM-L6-v2 | ChromaDB 内置，无需 OpenAI |
| LLM 分析 | Claude API (claude-opus-4-6) | Gap 分析 + 改写建议 |
| JD 抓取 | Jina Reader API | 合规、免费、一行代码 |
| CLI | Python argparse | 无前端依赖，终端直接运行 |

## 快速开始

### 1. 安装依赖

```bash
cd ai-job-matcher
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

### 2. 配置 API Key

```bash
cp .env.example .env
# 编辑 .env，填入 ANTHROPIC_API_KEY
```

### 3. 添加 JD 数据

**方式 A：手动粘贴（MVP）**
将 JD 文本复制到 `data/jds/` 目录，文件名格式：`公司名_岗位名.txt`

**方式 B：URL 批量抓取（推荐）**
```bash
# 单个 URL
python fetcher.py --url "https://www.zhipin.com/job_detail/xxxxx.html"

# 批量：编辑 data/jd_urls.txt，每行一个 URL
python fetcher.py --file data/jd_urls.txt
```

### 4. 运行 Gap 分析

```bash
# 基础用法
python main.py --resume 你的简历.md

# 完整参数
python main.py \
  --resume 你的简历.md \
  --jd-dir data/jds \
  --output-dir output \
  --model claude-opus-4-6

# 强制重建索引（新增大量 JD 后）
python main.py --resume 你的简历.md --reindex
```

### 5. 查看高频技能统计（积累 20+ 份 JD 后）

```bash
python skills_stats.py
python skills_stats.py --jd-dir data/jds --top 20
```

## 输出示例

```
📄 简历已加载：简历-AI应用工程师.md（2341 字符）
📚 正在加载 JD 知识库（来源：data/jds）...
✅ 新增 47 个文本块（来自 4 份 JD）
🔍 开始 RAG Gap 分析（模型：claude-opus-4-6）...
  → 正在从 JD 知识库多角度检索...
  → 调用 Claude API（claude-opus-4-6）分析中...
✅ 分析完成！报告已保存：output/gap_analysis_20260317_143022.md

══════════════════════════════════════════════════════════

### 1. 匹配优势
- Python + FastAPI 后端开发经验，匹配 JD 对 Python 精通的要求
- 独立开发 AI 语音对话产品（speakeasy），满足"从0到1"项目经验要求
...

### 2. 技能缺口
1. **RAG 知识库实战**
   - 缺什么：独立构建生产级 RAG 系统的项目经验
   - JD 原文："独立构建过至少1个生产级RAG知识库系统（从0到1）"
   - 补充建议：将 ai-job-matcher 本身作为 RAG 项目展示，在简历中详写 ChromaDB 向量化、多角度检索设计
...
```

## 项目结构

```
ai-job-matcher/
├── main.py          # CLI 入口（Gap 分析主流程）
├── ingestion.py     # JD 文本 → ChromaDB 向量化入库
├── analyzer.py      # 多角度 RAG 检索 + Claude API Gap 分析
├── reporter.py      # Markdown 报告生成
├── fetcher.py       # JD 批量抓取（Jina Reader API）
├── skills_stats.py  # 跨 JD 高频技能统计
├── data/
│   ├── jds/         # JD 文本文件（.txt，命名：公司名_岗位名.txt）
│   ├── resumes/     # 简历文本
│   └── jd_urls.txt  # URL 列表（批量抓取用）
├── output/          # 生成的分析报告（.md）
├── chroma_db/       # ChromaDB 持久化（自动创建，.gitignore 忽略）
├── requirements.txt
├── .env.example
└── README.md
```

## RAG 设计说明

本项目的 RAG pipeline 采用**多角度检索**策略，而非单一查询：

```python
RAG_QUERIES = [
    "必备技术技能和技术栈",           # → 找到技术硬要求
    "RAG 知识库 向量数据库 检索增强生成",  # → 找到 RAG 相关要求
    "AI Agent 框架 LangChain LlamaIndex",  # → 找到 Agent 相关要求
    "项目经验要求 从0到1 独立开发",     # → 找到项目经验要求
    "加分项和优先条件",               # → 找到差异化竞争点
]
```

5 个视角的检索结果拼接后送入 Claude，覆盖 JD 的全维度要求，避免单一查询的信息遗漏。

ChromaDB 使用本地 `all-MiniLM-L6-v2` 模型做 embedding，**无需 OpenAI API key**，第二次运行直接加载已有索引，无需重新向量化。

## 面试话术

> "我用 RAG 分析了 XX 份 AI 岗位 JD，提取高频技能需求，构建了 ChromaDB 向量知识库。
> 通过多角度语义检索，结合 Claude API 做简历 Gap 分析，输出缺口清单和改写建议。
> 这个项目覆盖了 RAG 全链路：文档分块、向量化、语义检索、LLM 推理和报告生成。"

---

## Roadmap

- [x] Phase 1：CLI + ChromaDB RAG + Claude Gap 分析（MVP）
- [x] Phase 2：Jina Reader 批量 JD 抓取 + 高频技能统计
- [ ] Phase 3：FastAPI 后端（`POST /analyze`、`GET /skills/trending`）
- [ ] Phase 4：单页 HTML 前端

---

*项目背景：转型 AI 工程师过程中，用自己的真实需求驱动 RAG 实战项目。*
