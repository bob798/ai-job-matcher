"""
api.py — FastAPI 后端（Phase 3）

端点：
  POST /analyze         上传简历文本 + 可选JD文本 → 返回 Gap 分析 JSON
  POST /jds/add         添加 JD 文本到知识库
  POST /jds/fetch       通过 URL 抓取 JD 并入库
  GET  /jds/count       查询知识库 JD 块数量
  GET  /skills/trending 返回高频技能排行

运行：
  uvicorn api:app --reload --port 8000
"""

from __future__ import annotations

import os
import shutil
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from ingestion import ingest_jds, get_collection
from analyzer import analyze_gap
from reporter import generate_report
from fetcher import fetch_jd_from_url, url_to_filename
from skills_stats import SKILL_KEYWORDS

load_dotenv()

app = FastAPI(
    title="ai-job-matcher API",
    description="AI 岗位简历 Gap 分析 — RAG + Claude API",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

JD_DIR = "data/jds"
PERSIST_DIR = "./chroma_db"
OUTPUT_DIR = "./output"


# ── 请求/响应模型 ──────────────────────────────────────────────────────────────

class AnalyzeRequest(BaseModel):
    resume: str           # 简历全文（Markdown 或纯文本）
    model: str = "deepseek-v3-250324"
    save_report: bool = True


class AddJDRequest(BaseModel):
    text: str             # JD 文本
    company: str = "unknown"
    position: str = "unknown"


class FetchJDRequest(BaseModel):
    url: str              # JD 页面 URL（通过 Jina Reader 抓取）
    reindex: bool = True  # 抓取后自动重建索引


class AnalyzeResponse(BaseModel):
    analysis: str         # Gap 分析 Markdown 正文
    jd_count: int         # 分析时知识库规模
    model: str
    report_path: str | None = None


class SkillTrend(BaseModel):
    skill: str
    jd_count: int
    coverage_pct: float


# ── 路由 ──────────────────────────────────────────────────────────────────────

@app.post("/analyze", response_model=AnalyzeResponse, summary="简历 Gap 分析")
async def analyze(req: AnalyzeRequest):
    """
    输入简历文本，基于 JD 知识库做 RAG Gap 分析。
    返回：缺口清单 + 关键词建议 + 改写示例 + 打招呼话术。
    """
    if not os.getenv("VOLCENGINE_API_KEY"):
        raise HTTPException(status_code=500, detail="VOLCENGINE_API_KEY 未设置")

    collection = get_collection(PERSIST_DIR)
    if collection.count() == 0:
        raise HTTPException(
            status_code=400,
            detail=f"JD 知识库为空，请先通过 POST /jds/add 或 POST /jds/fetch 入库 JD",
        )

    result = analyze_gap(req.resume, collection, model=req.model)

    report_path = None
    if req.save_report:
        report_path = generate_report(result, "api_upload", OUTPUT_DIR)

    return AnalyzeResponse(
        analysis=result["analysis"],
        jd_count=result["jd_count"],
        model=result["model"],
        report_path=report_path,
    )


@app.post("/jds/add", summary="手动添加 JD 文本")
async def add_jd(req: AddJDRequest):
    """将 JD 文本直接写入 data/jds/ 并重新索引。"""
    Path(JD_DIR).mkdir(parents=True, exist_ok=True)
    filename = f"{req.company}_{req.position}.txt"
    filepath = Path(JD_DIR) / filename

    # 避免覆盖已有文件：加时间戳后缀
    if filepath.exists():
        from datetime import datetime
        ts = datetime.now().strftime("%Y%m%d%H%M%S")
        filename = f"{req.company}_{req.position}_{ts}.txt"
        filepath = Path(JD_DIR) / filename

    filepath.write_text(req.text, encoding="utf-8")

    collection = ingest_jds(JD_DIR, PERSIST_DIR)
    return {"message": f"JD 已保存：{filename}", "total_chunks": collection.count()}


@app.post("/jds/fetch", summary="通过 URL 抓取 JD 并入库")
async def fetch_jd(req: FetchJDRequest):
    """使用 Jina Reader API 抓取 JD 页面，保存并入库。"""
    Path(JD_DIR).mkdir(parents=True, exist_ok=True)
    filename = url_to_filename(req.url)
    filepath = Path(JD_DIR) / filename

    try:
        content = fetch_jd_from_url(req.url)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"抓取失败：{e}")

    filepath.write_text(content, encoding="utf-8")

    total_chunks = 0
    if req.reindex:
        collection = ingest_jds(JD_DIR, PERSIST_DIR)
        total_chunks = collection.count()

    return {
        "message": f"JD 已保存：{filename}",
        "chars": len(content),
        "total_chunks": total_chunks,
    }


@app.get("/jds/count", summary="查询知识库规模")
async def jd_count():
    """返回当前 ChromaDB 知识库的文本块数量。"""
    collection = get_collection(PERSIST_DIR)
    txt_files = list(Path(JD_DIR).glob("*.txt")) if Path(JD_DIR).exists() else []
    return {
        "total_chunks": collection.count(),
        "jd_files": len(txt_files),
        "jd_dir": JD_DIR,
    }


@app.get("/skills/trending", response_model=list[SkillTrend], summary="高频技能排行")
async def skills_trending(top: int = 15):
    """统计 JD 知识库中各技能关键词的出现频率（需要 20+ 份 JD 才有意义）。"""
    from collections import Counter
    jd_path = Path(JD_DIR)
    txt_files = list(jd_path.glob("*.txt")) if jd_path.exists() else []

    if not txt_files:
        return []

    total = len(txt_files)
    skill_count: Counter = Counter()

    for f in txt_files:
        text = f.read_text(encoding="utf-8").lower()
        for skill, keywords in SKILL_KEYWORDS.items():
            if any(kw.lower() in text for kw in keywords):
                skill_count[skill] += 1

    return [
        SkillTrend(
            skill=skill,
            jd_count=count,
            coverage_pct=round(count / total * 100, 1),
        )
        for skill, count in skill_count.most_common(top)
    ]


@app.get("/", summary="健康检查")
async def root():
    return {"status": "ok", "project": "ai-job-matcher", "docs": "/docs"}
