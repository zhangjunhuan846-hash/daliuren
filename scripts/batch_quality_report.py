from pathlib import Path
import re
import csv
import json

BOOK_DIR = Path("resources/books_corrected")
REPORT_DIR = Path("resources/reports")
REPORT_DIR.mkdir(parents=True, exist_ok=True)

KEYWORDS = [
    "四课", "三传", "发用", "用神", "日干", "日支", "空亡",
    "贵人", "月将", "占时", "课体", "初传", "中传", "末传",
    "青龙", "朱雀", "勾陈", "六合", "螣蛇", "白虎",
    "太常", "玄武", "太阴", "天后", "天空", "八煞"
]

BAD_PATTERNS = [
    "三俱", "三傅", "四棵", "四果", "贵入", "王课",
    "元武", "句陈", "八耆", "用坤", "eeee", "@", "﹩"
]


def classify_quality(chinese_ratio, weird_ratio, keyword_total, bad_total):
    if chinese_ratio >= 0.55 and weird_ratio <= 0.02 and keyword_total >= 20 and bad_total <= 20:
        return "B"
    if chinese_ratio >= 0.45 and weird_ratio <= 0.05 and keyword_total >= 8:
        return "C"
    return "D"


rows = []

for path in sorted(BOOK_DIR.glob("*.txt")):
    text = path.read_text(encoding="utf-8", errors="ignore")
    total_chars = len(text)
    chinese_chars = len(re.findall(r"[\u4e00-\u9fff]", text))
    weird_chars = len(re.findall(
        r"[^\u4e00-\u9fffA-Za-z0-9，。！？；：、“”‘’（）《》\[\]\(\)\n\r\t\s\.\,\-]",
        text
    ))

    chinese_ratio = chinese_chars / total_chars if total_chars else 0
    weird_ratio = weird_chars / total_chars if total_chars else 0

    keyword_hits = {kw: text.count(kw) for kw in KEYWORDS}
    bad_hits = {kw: text.count(kw) for kw in BAD_PATTERNS if text.count(kw)}

    keyword_total = sum(keyword_hits.values())
    bad_total = sum(bad_hits.values())

    quality = classify_quality(chinese_ratio, weird_ratio, keyword_total, bad_total)

    rows.append({
        "title": path.stem,
        "file": str(path),
        "total_chars": total_chars,
        "chinese_chars": chinese_chars,
        "weird_chars": weird_chars,
        "chinese_ratio": round(chinese_ratio, 4),
        "weird_ratio": round(weird_ratio, 4),
        "keyword_total": keyword_total,
        "bad_total": bad_total,
        "quality": quality,
        "keyword_hits": json.dumps(keyword_hits, ensure_ascii=False),
        "bad_hits": json.dumps(bad_hits, ensure_ascii=False),
    })

csv_path = REPORT_DIR / "ocr_quality_report.csv"
json_path = REPORT_DIR / "ocr_quality_report.json"

with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else [])
    writer.writeheader()
    writer.writerows(rows)

json_path.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")

print(f"Saved CSV report: {csv_path}")
print(f"Saved JSON report: {json_path}")
print()
print("Summary:")
for r in rows:
    print(
        f"{r['title']}: quality={r['quality']}, "
        f"Chinese={r['chinese_ratio']:.2%}, "
        f"Weird={r['weird_ratio']:.2%}, "
        f"KeywordTotal={r['keyword_total']}, "
        f"BadTotal={r['bad_total']}"
    )
