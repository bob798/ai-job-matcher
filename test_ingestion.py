"""
test_ingestion.py — 验证 ChromaDB 入库和检索（无需 Claude API）

依赖就绪后运行：
    python test_ingestion.py
"""

import shutil
import tempfile
from pathlib import Path

from ingestion import ingest_jds, chunk_text, parse_filename_metadata


def test_chunk_text():
    text = "段落一内容，超过八十个字的段落才会被保留进入知识库。这里补充一些内容让它够长。\n\n太短\n\n段落三也有足够的内容，这里是第三段落的正文，确保它能通过最小长度过滤。"
    chunks = chunk_text(text)
    assert len(chunks) == 2, f"期望2个块，实际{len(chunks)}：{chunks}"
    print(f"✅ chunk_text：{len(chunks)} 个块")


def test_parse_filename_metadata():
    meta = parse_filename_metadata("alibaba_ai_engineer.txt")
    assert meta["company"] == "alibaba"
    assert meta["position"] == "ai_engineer"

    meta2 = parse_filename_metadata("unknown.txt")
    assert meta2["company"] == "unknown"
    print("✅ parse_filename_metadata：OK")


def test_ingest_and_query():
    # 在临时目录做完整入库+检索测试
    with tempfile.TemporaryDirectory() as tmpdir:
        jd_dir = Path(tmpdir) / "jds"
        jd_dir.mkdir()
        persist_dir = str(Path(tmpdir) / "chroma_db")

        # 写入测试 JD 文件
        (jd_dir / "test_ai_engineer.txt").write_text(
            "AI工程师岗位要求：熟悉RAG知识库、向量数据库、LangChain框架。\n\n"
            "必须掌握Python编程语言，有LlamaIndex使用经验者优先。\n\n"
            "需要有独立搭建Embedding向量检索系统的经验，熟悉ChromaDB或Milvus。\n\n"
            "加分项：有Agent开发经验，熟悉ReAct架构和工具调用。",
            encoding="utf-8",
        )

        # 入库
        collection = ingest_jds(str(jd_dir), persist_dir)
        count = collection.count()
        assert count > 0, f"入库失败，count={count}"
        print(f"✅ ingest_jds：写入 {count} 个块")

        # 语义检索
        results = collection.query(query_texts=["向量数据库技能要求"], n_results=2)
        docs = results["documents"][0]
        assert len(docs) > 0, "检索结果为空"
        assert any("RAG" in d or "向量" in d or "ChromaDB" in d for d in docs), f"检索内容不相关：{docs}"
        print(f"✅ query：检索到 {len(docs)} 个相关块")

        # 验证持久化（重新加载同一 persist_dir）
        from ingestion import get_collection
        collection2 = get_collection(persist_dir)
        assert collection2.count() == count, "持久化验证失败"
        print(f"✅ 持久化：重新加载后仍有 {collection2.count()} 个块（无需重新向量化）")

        # 验证增量（重复入库不会重复添加）
        collection3 = ingest_jds(str(jd_dir), persist_dir)
        assert collection3.count() == count, f"增量入库失败，期望{count}，实际{collection3.count()}"
        print(f"✅ 增量入库：重复运行不重复添加")


if __name__ == "__main__":
    print("=== ai-job-matcher 入库测试 ===\n")
    test_chunk_text()
    test_parse_filename_metadata()
    test_ingest_and_query()
    print("\n✅ 所有测试通过！RAG pipeline 基础逻辑正常。")
    print("\n下一步：设置 ANTHROPIC_API_KEY，运行完整 Gap 分析：")
    print("  python main.py --resume <简历路径> --jd-dir data/jds")
