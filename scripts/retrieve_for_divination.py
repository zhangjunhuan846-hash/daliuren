from pathlib import Path
import subprocess
import argparse
import sys
import os

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BOOK_QUERIES = {
    "毕法赋": "{base} 空亡 三传 发用 用神 课体",
    "壬归": "{base} 四课 三传 发用 用神 日干 日支 空亡",
    "大六壬指南": "{base} 占事 三传 贵人 空亡 用神",
    "断案": "{base} 案例 三传 用神 应期",
}


def run_retrieve(book, query, top_k):
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    cmd = [
        sys.executable, "scripts/retrieve_passages.py",
        "--book", book,
        "--query", query,
        "--top-k", str(top_k)
    ]
    print("\n" + "=" * 100)
    print(f"BOOK: {book}")
    print(f"QUERY: {query}")
    print("=" * 100)
    result = subprocess.run(
        cmd,
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
    )
    if result.stdout:
        print(result.stdout, end="")
    if result.stderr:
        print(result.stderr, end="", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", required=True, help="课盘关键词，例如：婚姻 三传 发用 空亡 贵人")
    parser.add_argument("--top-k", type=int, default=5)
    args = parser.parse_args()

    for book, template in BOOK_QUERIES.items():
        query = template.format(base=args.base)
        run_retrieve(book, query, args.top_k)


if __name__ == "__main__":
    main()
