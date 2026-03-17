"""
skills_stats.py — 跨 JD 高频技能统计（Phase 2 功能）

在积累 20+ 份 JD 后，统计各技能关键词的出现频率，验证趋势分析结论。
这是 RAG 项目"跨文档分析"价值真正发光的地方。

用法：
    python skills_stats.py
    python skills_stats.py --jd-dir data/jds --top 20
"""

import argparse
import re
from collections import Counter
from pathlib import Path

# AI 岗位高频技术关键词表（可扩展）
SKILL_KEYWORDS = {
    "RAG": ["rag", "retrieval augmented generation", "检索增强", "知识库检索"],
    "LangChain": ["langchain"],
    "LlamaIndex": ["llamaindex", "llama_index", "llama index"],
    "ChromaDB": ["chromadb", "chroma"],
    "Milvus": ["milvus"],
    "Pinecone": ["pinecone"],
    "向量数据库": ["向量数据库", "vector database", "vector store", "vectorstore"],
    "Agent": ["agent", "智能体", "react agent", "plan and execute"],
    "LLM": ["llm", "大模型", "language model"],
    "Prompt工程": ["prompt", "提示词", "prompt engineering", "prompt工程"],
    "Python": ["python"],
    "FastAPI": ["fastapi", "fast api"],
    "Docker": ["docker", "容器"],
    "Kubernetes": ["kubernetes", "k8s"],
    "微调": ["微调", "fine-tuning", "lora", "qlora", "finetuning"],
    "Embedding": ["embedding", "嵌入", "向量化"],
    "Claude": ["claude", "anthropic"],
    "OpenAI": ["openai", "gpt-4", "gpt4", "chatgpt"],
    "MCP": ["mcp", "model context protocol"],
    "多智能体": ["多智能体", "multi-agent", "multiagent", "a2a"],
}


def count_skills_in_file(filepath: Path) -> Counter:
    """统计单个 JD 文件中各技能的出现次数"""
    text = filepath.read_text(encoding="utf-8").lower()
    counts = Counter()
    for skill, keywords in SKILL_KEYWORDS.items():
        for kw in keywords:
            if kw.lower() in text:
                counts[skill] += 1
                break  # 一个技能在同一 JD 只计一次
    return counts


def analyze_skills(jd_dir: str, top_n: int = 15) -> None:
    """统计所有 JD 中各技能出现的 JD 数量（覆盖率）"""
    jd_path = Path(jd_dir)
    txt_files = list(jd_path.glob("*.txt"))

    if not txt_files:
        print(f"⚠️  {jd_dir} 下没有 JD 文件")
        return

    total = len(txt_files)
    print(f"📊 分析 {total} 份 JD 中的高频技能...\n")

    skill_jd_count = Counter()
    for f in txt_files:
        file_skills = count_skills_in_file(f)
        for skill in file_skills:
            skill_jd_count[skill] += 1

    # 输出排行
    print(f"{'排名':<4} {'技能':<15} {'JD覆盖数':<10} {'覆盖率'}")
    print("-" * 45)
    for rank, (skill, count) in enumerate(skill_jd_count.most_common(top_n), 1):
        pct = count / total * 100
        bar = "█" * int(pct / 5)
        print(f"{rank:<4} {skill:<15} {count}/{total:<8} {pct:5.1f}% {bar}")

    print(f"\n提示：覆盖率 ≥60% 的技能是简历中必须出现的关键词")


def main():
    parser = argparse.ArgumentParser(description="AI 岗位 JD 高频技能统计")
    parser.add_argument("--jd-dir", default="data/jds", help="JD 目录（默认：data/jds）")
    parser.add_argument("--top", type=int, default=15, help="显示前 N 个技能（默认：15）")
    args = parser.parse_args()
    analyze_skills(args.jd_dir, args.top)


if __name__ == "__main__":
    main()
