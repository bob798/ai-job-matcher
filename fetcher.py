"""
fetcher.py — JD 批量抓取（Phase 2）

通过 Jina Reader API 将网页 URL 转为干净的 Markdown 文本，保存到 data/jds/。
Jina Reader 合规、免费、一行代码搞定，无需爬虫反反爬。

用法：
    # 单个 URL
    python fetcher.py --url "https://www.zhipin.com/job/xxxxx"

    # 批量（URL 列表文件，每行一个 URL，# 开头为注释）
    python fetcher.py --file data/jd_urls.txt

    # 抓取后自动重新索引
    python fetcher.py --file data/jd_urls.txt --reindex
"""

import argparse
import re
import sys
from pathlib import Path

import requests


JINA_BASE = "https://r.jina.ai/"
DEFAULT_JD_DIR = "data/jds"
REQUEST_TIMEOUT = 30


def fetch_jd_from_url(url: str) -> str:
    """
    通过 Jina Reader API 抓取 URL，返回干净的 Markdown 文本。

    Jina Reader 格式：https://r.jina.ai/{原始URL}
    返回内容已去除导航、广告等噪音，适合直接入 RAG 知识库。
    """
    jina_url = f"{JINA_BASE}{url}"
    response = requests.get(jina_url, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()
    return response.text


def url_to_filename(url: str) -> str:
    """
    从 URL 生成合法文件名（保留域名 + 路径关键部分）。
    例：https://www.zhipin.com/job/123?city=101010100 → zhipin.com_job_123.txt
    """
    clean = re.sub(r"https?://", "", url)
    clean = re.sub(r"\?.*$", "", clean)          # 去掉 query string
    clean = re.sub(r"[^\w\-.]", "_", clean)      # 特殊字符转下划线
    clean = re.sub(r"_+", "_", clean).strip("_") # 合并连续下划线
    return clean[:80] + ".txt"


def fetch_single(url: str, output_dir: str = DEFAULT_JD_DIR) -> "str | None":
    """抓取单个 URL，保存到 output_dir，返回保存路径"""
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    filename = url_to_filename(url)
    filepath = output_path / filename

    if filepath.exists():
        print(f"  ⏭️  已存在，跳过：{filename}")
        return str(filepath)

    try:
        content = fetch_jd_from_url(url)
        filepath.write_text(content, encoding="utf-8")
        print(f"  ✅ 已保存：{filename}（{len(content)} 字符）")
        return str(filepath)
    except requests.HTTPError as e:
        print(f"  ❌ HTTP 错误 {e.response.status_code}：{url}")
    except requests.Timeout:
        print(f"  ❌ 超时（>{REQUEST_TIMEOUT}s）：{url}")
    except Exception as e:
        print(f"  ❌ 失败：{e}")
    return None


def fetch_from_file(urls_file: str, output_dir: str = DEFAULT_JD_DIR) -> list[str]:
    """
    批量抓取：从文本文件读取 URL 列表（每行一个，# 开头为注释）。
    返回成功保存的文件路径列表。
    """
    urls_path = Path(urls_file)
    if not urls_path.exists():
        print(f"错误：URL 文件不存在：{urls_file}")
        return []

    urls = [
        line.strip()
        for line in urls_path.read_text().splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]

    if not urls:
        print("URL 列表为空")
        return []

    print(f"共 {len(urls)} 个 URL，开始抓取...\n")
    saved = []
    for i, url in enumerate(urls, 1):
        print(f"[{i}/{len(urls)}] {url}")
        path = fetch_single(url, output_dir)
        if path:
            saved.append(path)

    print(f"\n完成：{len(saved)}/{len(urls)} 个成功保存到 {output_dir}/")
    return saved


def main():
    parser = argparse.ArgumentParser(description="JD 批量抓取工具（Jina Reader API）")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--url", help="单个 JD 页面 URL")
    group.add_argument("--file", help="URL 列表文件路径（每行一个 URL）")
    parser.add_argument("--output-dir", default=DEFAULT_JD_DIR, help=f"保存目录（默认：{DEFAULT_JD_DIR}）")
    parser.add_argument("--reindex", action="store_true", help="抓取完成后自动重新索引到 ChromaDB")
    args = parser.parse_args()

    if args.url:
        result = fetch_single(args.url, args.output_dir)
        if not result:
            sys.exit(1)
    else:
        results = fetch_from_file(args.file, args.output_dir)
        if not results:
            sys.exit(1)

    if args.reindex:
        print("\n📚 重新索引 JD 知识库...")
        from ingestion import ingest_jds
        collection = ingest_jds(args.output_dir)
        print(f"索引完成，当前共 {collection.count()} 个文本块")


if __name__ == "__main__":
    main()
