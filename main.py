"""
main.py — CLI 入口

用法：
    python main.py --resume 面试/简历-AI应用工程师.md --jd-dir data/jds
    python main.py --resume data/resumes/resume.txt --jd-dir data/jds --model claude-opus-4-6
    python main.py --resume ... --reindex   # 强制重新向量化所有 JD
"""

import argparse
import os
import shutil
import sys
from pathlib import Path

from dotenv import load_dotenv

from ingestion import ingest_jds
from analyzer import analyze_gap
from reporter import generate_report


def main():
    load_dotenv()

    parser = argparse.ArgumentParser(
        description="AI 岗位简历 Gap 分析工具（RAG + Claude API）",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例：
  python main.py --resume 面试/简历-AI应用工程师.md
  python main.py --resume data/resumes/resume.txt --jd-dir data/jds --model claude-opus-4-6
  python main.py --resume ... --reindex        # 强制重建索引
  python fetcher.py --url <JD网页URL>           # 先抓取 JD
  python skills_stats.py                        # 查看高频技能统计
        """,
    )
    parser.add_argument(
        "--resume",
        required=True,
        help="简历文件路径（.md 或 .txt）",
    )
    parser.add_argument(
        "--jd-dir",
        default="data/jds",
        help="JD 文本目录（默认：data/jds）",
    )
    parser.add_argument(
        "--output-dir",
        default="output",
        help="报告输出目录（默认：output）",
    )
    parser.add_argument(
        "--model",
        default="claude-opus-4-6",
        help="Claude 模型 ID（默认：claude-opus-4-6）",
    )
    parser.add_argument(
        "--reindex",
        action="store_true",
        help="强制删除旧索引，重新向量化所有 JD",
    )
    args = parser.parse_args()

    # ── 检查 API Key ──────────────────────────────────────────────────────
    if not os.getenv("ANTHROPIC_API_KEY"):
        print("❌ 错误：请设置 ANTHROPIC_API_KEY 环境变量")
        print("   方法1：export ANTHROPIC_API_KEY=sk-ant-...")
        print("   方法2：在项目根目录创建 .env 文件，写入 ANTHROPIC_API_KEY=sk-ant-...")
        sys.exit(1)

    # ── 读取简历 ───────────────────────────────────────────────────────────
    resume_path = Path(args.resume)
    if not resume_path.exists():
        print(f"❌ 错误：简历文件不存在：{args.resume}")
        sys.exit(1)
    resume_text = resume_path.read_text(encoding="utf-8")
    print(f"\n📄 简历已加载：{resume_path.name}（{len(resume_text)} 字符）")

    # ── 入库 JD ────────────────────────────────────────────────────────────
    persist_dir = "./chroma_db"
    if args.reindex and Path(persist_dir).exists():
        shutil.rmtree(persist_dir)
        print("🗑️  已清除旧索引")

    print(f"\n📚 正在加载 JD 知识库（来源：{args.jd_dir}）...")
    collection = ingest_jds(args.jd_dir, persist_dir)

    jd_count = collection.count()
    if jd_count == 0:
        print(f"\n⚠️  JD 知识库为空，请先向 {args.jd_dir}/ 添加 JD 文本文件")
        print("   快速方法：python fetcher.py --url <BOSS直聘或拉勾JD链接>")
        print("   手动方法：将 JD 文本复制到 data/jds/公司名_岗位名.txt")
        sys.exit(1)

    print(f"   知识库规模：{jd_count} 个文本块")

    # ── Gap 分析 ───────────────────────────────────────────────────────────
    print(f"\n🔍 开始 RAG Gap 分析（模型：{args.model}）...")
    result = analyze_gap(resume_text, collection, model=args.model)

    # ── 生成报告 ───────────────────────────────────────────────────────────
    report_path = generate_report(result, str(resume_path), args.output_dir)

    print(f"\n✅ 分析完成！报告已保存：{report_path}")
    print("\n" + "═" * 60)
    print(result["analysis"])
    print("═" * 60)
    print(f"\n完整报告（含 RAG 检索原文）：{report_path}")


if __name__ == "__main__":
    main()
