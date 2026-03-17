"""
reporter.py — Markdown 报告生成

将 Gap 分析结果输出为结构化 Markdown 报告，保存到 output/ 目录。
"""

from pathlib import Path
from datetime import datetime


def generate_report(
    result: dict,
    resume_path: str,
    output_dir: str = "./output",
) -> str:
    """
    生成 Markdown 格式的 Gap 分析报告。

    Args:
        result: analyze_gap() 返回的 dict
        resume_path: 简历文件路径（用于报告 header）
        output_dir: 输出目录

    Returns:
        生成的报告文件路径
    """
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_file = output_path / f"gap_analysis_{timestamp}.md"

    report = f"""# AI 岗位简历 Gap 分析报告

| 字段 | 值 |
|------|-----|
| 生成时间 | {datetime.now().strftime("%Y-%m-%d %H:%M:%S")} |
| 简历来源 | `{resume_path}` |
| 分析模型 | `{result.get("model", "unknown")}` |
| JD 知识库规模 | {result.get("jd_count", 0)} 个文本块 |

---

{result["analysis"]}

---

## 附录：RAG 检索上下文

<details>
<summary>点击展开 JD 知识库检索原文（共 {len(RAG_QUERY_LABELS)} 个检索视角）</summary>

{result["rag_context"]}

</details>
"""

    report_file.write_text(report, encoding="utf-8")
    return str(report_file)


# 与 analyzer.py 中 RAG_QUERIES 保持同步，用于报告 meta
RAG_QUERY_LABELS = [
    "必备技术技能和技术栈",
    "RAG 知识库 向量数据库",
    "AI Agent 框架",
    "项目经验要求",
    "加分项",
]
