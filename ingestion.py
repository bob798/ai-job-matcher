"""
ingestion.py — JD 文本 → ChromaDB 向量化入库

流程：读取 data/jds/ 下所有 .txt 文件 → 分块 → 向量化 → ChromaDB 持久化
每个 chunk 保留 metadata（公司名、岗位名、来源文件），支持增量入库（已存在的 chunk 跳过）
"""

import chromadb
from pathlib import Path


def parse_filename_metadata(filename: str) -> dict:
    """
    从文件名解析 metadata。
    命名约定：公司名_岗位名.txt（下划线分隔）
    例：alibaba_ai_engineer.txt → company=alibaba, position=ai_engineer
    """
    stem = Path(filename).stem
    parts = stem.split("_", 1)
    return {
        "filename": filename,
        "company": parts[0] if len(parts) > 1 else stem,
        "position": parts[1] if len(parts) > 1 else stem,
    }


def chunk_text(text: str, min_chars: int = 80) -> list[str]:
    """
    按段落分块，过滤掉太短的段落。
    段落间空行作为分隔符（Markdown 友好）。
    """
    paragraphs = text.split("\n\n")
    return [p.strip() for p in paragraphs if len(p.strip()) >= min_chars]


def ingest_jds(jd_dir: str, persist_dir: str = "./chroma_db") -> chromadb.Collection:
    """
    将 jd_dir 下所有 .txt 文件入库到 ChromaDB。

    Args:
        jd_dir: JD 文本文件目录
        persist_dir: ChromaDB 持久化路径

    Returns:
        ChromaDB collection 对象（可直接用于查询）
    """
    jd_path = Path(jd_dir)
    if not jd_path.exists():
        raise FileNotFoundError(f"JD 目录不存在：{jd_dir}")

    # ChromaDB 持久化客户端（第二次运行直接加载，无需重新向量化）
    client = chromadb.PersistentClient(path=persist_dir)
    collection = client.get_or_create_collection(
        name="jd_collection",
        metadata={"hnsw:space": "cosine"},
    )

    txt_files = list(jd_path.glob("*.txt"))
    if not txt_files:
        print(f"⚠️  {jd_dir} 下没有找到 .txt 文件")
        return collection

    new_docs, new_metas, new_ids = [], [], []

    for txt_file in txt_files:
        content = txt_file.read_text(encoding="utf-8")
        meta = parse_filename_metadata(txt_file.name)
        chunks = chunk_text(content)

        for idx, chunk in enumerate(chunks):
            chunk_id = f"{txt_file.stem}__chunk{idx}"
            # 增量：已存在则跳过（ChromaDB get 是精确匹配）
            existing = collection.get(ids=[chunk_id])
            if existing["ids"]:
                continue
            new_docs.append(chunk)
            new_metas.append(meta)
            new_ids.append(chunk_id)

    if new_docs:
        collection.add(documents=new_docs, metadatas=new_metas, ids=new_ids)
        print(f"✅ 新增 {len(new_docs)} 个文本块（来自 {len(txt_files)} 份 JD）")
    else:
        print(f"✅ JD 知识库已是最新（{collection.count()} 个块已缓存，无需重新向量化）")

    return collection


def get_collection(persist_dir: str = "./chroma_db") -> chromadb.Collection:
    """加载已存在的 collection（不触发入库）"""
    client = chromadb.PersistentClient(path=persist_dir)
    return client.get_or_create_collection(
        name="jd_collection",
        metadata={"hnsw:space": "cosine"},
    )
