"""
ingestion.py — JD 文本 → ChromaDB 向量化入库

Embedding 使用硅基流动（Silicon Flow）API：
  - 模型：BAAI/bge-large-zh-v1.5（专为中文优化）
  - 免费注册：https://siliconflow.cn
  - 配置：.env 中设置 SILICONFLOW_API_KEY

ChromaDB 持久化：第二次运行直接加载，无需重新向量化。
"""

import os
from pathlib import Path
from typing import List

import chromadb
from chromadb import Documents, EmbeddingFunction, Embeddings
from openai import OpenAI


class SiliconFlowEmbedding(EmbeddingFunction):
    """
    ChromaDB 自定义 Embedding 函数，调用硅基流动 API。
    模型 BAAI/bge-large-zh-v1.5 对中文 JD 文本效果最好。
    """

    def __init__(self):
        api_key = os.getenv("SILICONFLOW_API_KEY")
        if not api_key:
            raise EnvironmentError(
                "请设置环境变量 SILICONFLOW_API_KEY\n"
                "免费注册：https://siliconflow.cn\n"
                "注册后在控制台 → API Keys 获取"
            )
        self.client = OpenAI(
            api_key=api_key,
            base_url="https://api.siliconflow.cn/v1",
        )
        self.model = "BAAI/bge-large-zh-v1.5"

    def __call__(self, input: Documents) -> Embeddings:
        # 硅基流动限制每批最多 32 条，分批处理后合并
        batch_size = 32
        all_embeddings = []
        for i in range(0, len(input), batch_size):
            batch = input[i : i + batch_size]
            response = self.client.embeddings.create(model=self.model, input=batch)
            all_embeddings.extend(item.embedding for item in response.data)
        return all_embeddings


def parse_filename_metadata(filename: str) -> dict:
    """
    从文件名解析 metadata。
    命名约定：公司名_岗位名.txt（下划线分隔）
    """
    stem = Path(filename).stem
    parts = stem.split("_", 1)
    return {
        "filename": filename,
        "company": parts[0] if len(parts) > 1 else stem,
        "position": parts[1] if len(parts) > 1 else stem,
    }


def chunk_text(text: str, min_chars: int = 30) -> List[str]:
    """
    按段落分块，过滤掉太短的段落。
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
        ChromaDB collection 对象
    """
    jd_path = Path(jd_dir)
    if not jd_path.exists():
        raise FileNotFoundError(f"JD 目录不存在：{jd_dir}")

    ef = SiliconFlowEmbedding()
    client = chromadb.PersistentClient(path=persist_dir)
    collection = client.get_or_create_collection(
        name="jd_collection",
        embedding_function=ef,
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
        print(f"✅ JD 知识库已是最新（{collection.count()} 个块已缓存）")

    return collection


def get_collection(persist_dir: str = "./chroma_db") -> chromadb.Collection:
    """加载已存在的 collection（不触发入库）"""
    ef = SiliconFlowEmbedding()
    client = chromadb.PersistentClient(path=persist_dir)
    return client.get_or_create_collection(
        name="jd_collection",
        embedding_function=ef,
        metadata={"hnsw:space": "cosine"},
    )
