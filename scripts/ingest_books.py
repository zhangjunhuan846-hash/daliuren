#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build a lightweight keyword index for Da Liu Ren books.

Default sources:
- resources/books_corrected/*.txt, *.md
- resources/books_raw_md/*.md

The script is intentionally dependency-free so it can run in Codex/Claude local sandboxes.
"""

from pathlib import Path
import argparse
import json
import re
from datetime import datetime

DEFAULT_BOOK_DIRS = [Path("resources/books_corrected"), Path("resources/books_raw_md")]
INDEX_DIR = Path("resources/index")
INDEX_FILE = INDEX_DIR / "book_chunks.jsonl"
STATS_FILE = INDEX_DIR / "book_stats.json"

CHUNK_SIZE = 900
OVERLAP = 120

ROLE_MAP = {
    "壬归": ["四课三传", "发用判断", "用神取象", "课体解释", "空亡判断"],
    "毕法": ["毕法规则", "课体规则", "空亡规则", "三传规则"],
    "指南": ["分类占断", "占验案例", "用神判断"],
    "断案": ["案例断课", "取象", "应期"],
    "心镜": ["古籍歌诀", "课体解释", "断法原则"],
    "直指": ["总汇古籍", "规则校验", "分类占断"],
    "六壬神课大全": ["总汇古籍", "规则校验", "术语解释"],
}


def normalize_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    # Markdown: keep headings as structure, remove image links and excessive links.
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = OVERLAP):
    chunks = []
    start = 0
    n = len(text)
    while start < n:
        end = min(start + chunk_size, n)
        chunk = text[start:end]
        if end < n:
            cut_points = [chunk.rfind(x) for x in ("。", "\n##", "\n#", "\n", "；", "，")]
            cut = max(cut_points)
            if cut > chunk_size * 0.55:
                end = start + cut + 1
                chunk = text[start:end]
        chunk = chunk.strip()
        if chunk:
            chunks.append((start, end, chunk))
        if end >= n:
            break
        start = max(0, end - overlap)
    return chunks


def detect_book_role(filename: str):
    roles = []
    for key, vals in ROLE_MAP.items():
        if key in filename:
            roles.extend(vals)
    return list(dict.fromkeys(roles or ["六壬文献"]))


def collect_book_files(book_dirs):
    files = []
    seen = set()
    for book_dir in book_dirs:
        for pattern in ("*.txt", "*.md"):
            for path in sorted(book_dir.glob(pattern)):
                if path.name.upper() == "README.MD":
                    continue
                key = path.resolve()
                if key not in seen:
                    files.append(path)
                    seen.add(key)
    return files


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--book-dir", action="append", default=[], help="额外书籍目录，可重复传入")
    parser.add_argument("--chunk-size", type=int, default=CHUNK_SIZE)
    parser.add_argument("--overlap", type=int, default=OVERLAP)
    args = parser.parse_args()

    book_dirs = DEFAULT_BOOK_DIRS + [Path(x) for x in args.book_dir]
    INDEX_DIR.mkdir(parents=True, exist_ok=True)
    book_files = collect_book_files(book_dirs)
    if not book_files:
        raise SystemExit(f"No .txt or .md files found in: {', '.join(str(x) for x in book_dirs)}")

    total_chunks = 0
    stats = {
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "book_dirs": [d.as_posix() for d in book_dirs],
        "index_file": INDEX_FILE.as_posix(),
        "books": [],
    }

    with INDEX_FILE.open("w", encoding="utf-8") as fout:
        for path in book_files:
            text = normalize_text(path.read_text(encoding="utf-8", errors="ignore"))
            chunks = chunk_text(text, args.chunk_size, args.overlap)
            book_id = path.stem
            roles = detect_book_role(path.name)
            quality = "B" if ("壬归" in path.name or "毕法" in path.name) else "unknown"
            for i, (start, end, chunk) in enumerate(chunks, 1):
                record = {
                    "book_id": book_id,
                    "title": path.stem,
                    "source_file": path.as_posix(),
                    "chunk_id": f"{book_id}_{i:05d}",
                    "chunk_index": i,
                    "char_start": start,
                    "char_end": end,
                    "quality": quality,
                    "roles": roles,
                    "text": chunk,
                }
                fout.write(json.dumps(record, ensure_ascii=False) + "\n")
            total_chunks += len(chunks)
            stats["books"].append({
                "book_id": book_id,
                "title": path.stem,
                "source_file": path.as_posix(),
                "chars": len(text),
                "chunks": len(chunks),
                "roles": roles,
            })

    stats["total_books"] = len(book_files)
    stats["total_chunks"] = total_chunks
    STATS_FILE.write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Indexed books: {len(book_files)}")
    print(f"Total chunks: {total_chunks}")
    print(f"Index saved to: {INDEX_FILE}")
    print(f"Stats saved to: {STATS_FILE}")


if __name__ == "__main__":
    main()
