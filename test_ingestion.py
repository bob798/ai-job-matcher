"""
test_ingestion.py — 验证 RAG pipeline 各层逻辑

分两部分：
  1. 无需 API Key：测试分块、metadata 解析等纯本地逻辑
  2. 需要 API Key：测试完整入库 + 检索（需要 SILICONFLOW_API_KEY）

运行：
    python test_ingestion.py            # 全部测试（需要配置 .env）
    python test_ingestion.py --local    # 只跑本地逻辑测试
"""

import argparse
import shutil
import tempfile
from pathlib import Path

from dotenv import load_dotenv

from ingestion import chunk_text, parse_filename_metadata

load_dotenv()


# ── 本地逻辑测试（无需 API）────────────────────────────────────────────────────

def test_chunk_text():
    text = "段落一：熟悉RAG知识库和向量数据库，有LangChain实战经验。\n\n短\n\n段落三：需要独立构建过AI Agent应用，熟悉Embedding和向量检索全链路。"
    chunks = chunk_text(text)
    assert len(chunks) == 2, f"期望2个块，实际{len(chunks)}：{chunks}"
    print(f"✅ chunk_text：{len(chunks)} 个块（min_chars=30，短段落已过滤）")


def test_parse_filename_metadata():
    meta = parse_filename_metadata("alibaba_ai_engineer.txt")
    assert meta["company"] == "alibaba"
    assert meta["position"] == "ai_engineer"

    meta2 = parse_filename_metadata("unknown.txt")
    assert meta2["company"] == "unknown"
    print("✅ parse_filename_metadata：OK")


# ── 完整 RAG pipeline 测试（需要 SILICONFLOW_API_KEY）───────────────────────────

def test_ingest_and_query():
    from ingestion import ingest_jds, get_collection

    with tempfile.TemporaryDirectory() as tmpdir:
        jd_dir = Path(tmpdir) / "jds"
        jd_dir.mkdir()
        persist_dir = str(Path(tmpdir) / "chroma_db")

        (jd_dir / "test_ai_engineer.txt").write_text(
            "AI工程师岗位要求：熟悉RAG知识库、向量数据库、LangChain框架。\n\n"
            "必须掌握Python编程语言，有LlamaIndex使用经验者优先。\n\n"
            "需要有独立搭建Embedding向量检索系统的经验，熟悉ChromaDB或Milvus。\n\n"
            "加分项：有Agent开发经验，熟悉ReAct架构和工具调用。",
            encoding="utf-8",
        )

        print("  → 调用 SiliconFlow API 向量化...")
        collection = ingest_jds(str(jd_dir), persist_dir)
        count = collection.count()
        assert count > 0, f"入库失败，count={count}"
        print(f"✅ ingest_jds：写入 {count} 个块")

        results = collection.query(query_texts=["向量数据库技能要求"], n_results=2)
        docs = results["documents"][0]
        assert len(docs) > 0, "检索结果为空"
        print(f"✅ query：检索到 {len(docs)} 个相关块")

        # 验证持久化
        collection2 = get_collection(persist_dir)
        assert collection2.count() == count
        print(f"✅ 持久化：重新加载后仍有 {collection2.count()} 个块")

        # 验证增量（不重复添加）
        collection3 = ingest_jds(str(jd_dir), persist_dir)
        assert collection3.count() == count
        print(f"✅ 增量入库：重复运行不重复添加")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--local", action="store_true", help="只跑本地逻辑测试，不调用 API")
    args = parser.parse_args()

    print("=== ai-job-matcher Pipeline 测试 ===\n")

    print("── 本地逻辑测试 ──")
    test_chunk_text()
    test_parse_filename_metadata()

    if args.local:
        print("\n✅ 本地测试通过（跳过 API 测试）")
        return

    print("\n── RAG pipeline 测试（调用 SiliconFlow Embedding API）──")
    import os
    if not os.getenv("SILICONFLOW_API_KEY"):
        print("⚠️  SILICONFLOW_API_KEY 未设置，跳过 API 测试")
        print("   配置好 .env 后重新运行，或加 --local 只跑本地测试")
        return

    test_ingest_and_query()

    print("\n✅ 全部测试通过！RAG pipeline 正常。")
    print("\n下一步：")
    print("  python main.py --resume /path/to/简历.md --jd-dir data/jds")


if __name__ == "__main__":
    main()
