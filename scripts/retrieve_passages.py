from pathlib import Path
import argparse
import json
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

INDEX_FILE = Path("resources/index/book_chunks.jsonl")

DEFAULT_TERMS = [
    "四课", "三传", "发用", "初传", "中传", "末传",
    "用神", "贵人", "空亡", "日干", "日支",
    "干上", "支上", "青龙", "朱雀", "勾陈", "六合",
    "螣蛇", "白虎", "太常", "玄武", "太阴", "天后", "天空",
    "八煞", "课体", "占时", "月将"
]


def load_chunks():
    if not INDEX_FILE.exists():
        raise SystemExit(f"Index not found: {INDEX_FILE}. Run python scripts/ingest_books.py first.")

    chunks = []
    with INDEX_FILE.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                chunks.append(json.loads(line))
    return chunks


def extract_terms(query):
    terms = []

    for t in DEFAULT_TERMS:
        if t in query:
            terms.append(t)

    # 额外拆分用户输入
    for item in re.split(r"[\s,，。；;、]+", query):
        item = item.strip()
        if len(item) >= 2 and item not in terms:
            terms.append(item)

    return terms


def score_chunk(chunk, query, terms):
    text = chunk["text"]
    score = 0

    if query and query in text:
        score += 20

    for t in terms:
        c = text.count(t)
        if c:
            score += c * 5

    # 角色加权
    roles = "".join(chunk.get("roles", []))
    for t in terms:
        if t in roles:
            score += 3

    return score


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--query", required=True, help="检索关键词，例如：三传 发用 空亡")
    parser.add_argument("--book", default="", help="限定书名，例如：壬归")
    parser.add_argument("--top-k", type=int, default=8)
    args = parser.parse_args()

    chunks = load_chunks()
    terms = extract_terms(args.query)

    scored = []
    for ch in chunks:
        if args.book and args.book not in ch["title"]:
            continue
        s = score_chunk(ch, args.query, terms)
        if s > 0:
            scored.append((s, ch))

    scored.sort(key=lambda x: x[0], reverse=True)

    print(f"Query: {args.query}")
    print(f"Terms: {terms}")
    print(f"Book filter: {args.book or 'ALL'}")
    print(f"Matches: {len(scored)}")
    print("=" * 80)

    for rank, (score, ch) in enumerate(scored[:args.top_k], 1):
        text = ch["text"].replace("\n", " ")
        if len(text) > 500:
            text = text[:500] + "..."

        print(f"[{rank}] score={score}")
        print(f"book={ch['title']} chunk={ch['chunk_id']} quality={ch.get('quality')}")
        print(text)
        print("-" * 80)


if __name__ == "__main__":
    main()
