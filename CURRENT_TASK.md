# ai-job-matcher 当前任务

> 更新于 2026-03-17

## 状态

MVP 已跑通：4 份 JD 入库 → RAG 检索 → DeepSeek Gap 分析 → 报告输出 ✅

---

## 下一步（按优先级）

### 1. 扩充 JD 语料库（目标：20+ 份）

RAG 在 20+ 份 JD 时才真正发挥跨文档检索价值。

```bash
# 用 Jina Reader 抓取 JD 页面（一行一个 URL）
python fetcher.py --url "https://www.zhipin.com/job_detail/xxxxx.html"

# 或批量：编辑 data/jd_urls.txt，每行一个 URL
python fetcher.py --file data/jd_urls.txt --reindex
```

抓完后跑趋势分析：
```bash
python skills_stats.py
```

---

### 2. 补充简历缺口（Gap 分析结论落地）

当前分析识别出 4 个核心缺口，按优先级处理：

| 缺口 | 补充方式 | 目标项目 |
|------|---------|---------|
| Milvus/Pinecone 向量数据库 | 在 ai-job-matcher 中加 Milvus 对比实验 | ai-job-matcher |
| LangChain/LlamaIndex 框架 | 用 LangChain 重写 analyzer.py 的检索链 | ai-job-matcher |
| K8s 部署经验 | Speakeasy 项目补 K8s 部署文档 | speakeasy |
| ReAct Agent 架构 | ai-skills 新增 ReAct 模式 Skill | ai-skills |

---

### 3. 更新简历（直接可用的改写）

将 Gap 分析输出的 3 条改写示例更新到简历：

- `面试/简历-AI应用工程师.md`
- 补充 10 个 ATS 关键词（已有清单，见 `output/gap_analysis_20260317_170440.md`）

---

### 4. Phase 3：FastAPI 后端（可选，本周内）

`api.py` 骨架已写好，启动只需：

```bash
pip install fastapi uvicorn
uvicorn api:app --reload --port 8000
# 访问 http://localhost:8000/docs 查看接口
```

---

## 已完成

- [x] MVP 跑通（2026-03-17）：CLI + ChromaDB + SiliconFlow Embedding + DeepSeek Gap 分析
- [x] 4 份真实 JD 入库（AI工程师×3 + 大模型售前×1）
- [x] 首次 Gap 分析报告：`output/gap_analysis_20260317_170440.md`
