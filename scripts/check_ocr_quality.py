from pathlib import Path
import re
import sys
from collections import Counter

KEYWORDS = [
    "壬归", "四课", "三传", "发用", "初传", "中传", "末传",
    "贵人", "月将", "占时", "日干", "日支", "空亡",
    "玄武", "螣蛇", "六合", "勾陈", "青龙", "白虎", "天空", "天后",
    "干上", "支上", "课体", "用神"
]

BAD_PATTERNS = [
    "三傅", "四棵", "四果", "贵入", "王课", "元武", "句陈",
    "eeee", "%%%%", "@", "﹩", "【 】"
]


def main(path):
    text = Path(path).read_text(encoding="utf-8", errors="ignore")
    total_chars = len(text)
    chinese_chars = len(re.findall(r"[\u4e00-\u9fff]", text))
    weird_chars = len(re.findall(r"[^\u4e00-\u9fffA-Za-z0-9，。！？；：、“”‘’（）《》\[\]\(\)\n\r\t\s\.\,\-]", text))

    print("===== OCR QUALITY REPORT =====")
    print(f"File: {path}")
    print(f"Total chars: {total_chars}")
    print(f"Chinese chars: {chinese_chars}")
    print(f"Weird chars: {weird_chars}")
    if total_chars:
        print(f"Chinese ratio: {chinese_chars / total_chars:.2%}")
        print(f"Weird ratio: {weird_chars / total_chars:.2%}")

    print("\n===== Keyword Hits =====")
    for kw in KEYWORDS:
        print(f"{kw}: {text.count(kw)}")

    print("\n===== Bad Pattern Hits =====")
    for bad in BAD_PATTERNS:
        c = text.count(bad)
        if c:
            print(f"{bad}: {c}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python scripts/check_ocr_quality.py text_file")
        sys.exit(1)
    main(sys.argv[1])
