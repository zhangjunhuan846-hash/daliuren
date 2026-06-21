from pathlib import Path
import json
import csv

BOOK_DIR = Path("resources/books_corrected")
REPORT_CSV = Path("resources/reports/ocr_quality_report.csv")
MANIFEST = Path("resources/books_metadata/book_manifest.yaml")

ROLE_MAP = {
    "壬归": ["四课三传", "发用判断", "用神取象", "空亡判断"],
    "毕法": ["毕法规则", "课体规则", "空亡规则", "三传规则"],
    "指南": ["分类占断", "占验案例", "用神判断"],
    "断案": ["案例断课", "取象", "应期"],
    "课经": ["课体", "课格", "四课三传"],
    "心镜": ["古籍歌诀", "课体解释", "断法原则"],
    "六壬大全": ["总汇古籍", "规则校验", "术语解释"],
    "壬占汇选": ["占验案例", "分类占断"],
    "六壬辨疑": ["辨误", "规则校验"],
}


def infer_roles(title):
    roles = []
    for key, vals in ROLE_MAP.items():
        if key in title:
            roles.extend(vals)
    return roles or ["六壬文献"]


def load_quality():
    quality = {}
    if REPORT_CSV.exists():
        with REPORT_CSV.open("r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row in reader:
                quality[row["title"]] = row.get("quality", "unknown")
    return quality


def yaml_list(items, indent=6):
    return "\n".join(" " * indent + f"- {x}" for x in items)


quality_map = load_quality()

MANIFEST.parent.mkdir(parents=True, exist_ok=True)

lines = ["books:"]

for path in sorted(BOOK_DIR.glob("*.txt")):
    title = path.stem
    q = quality_map.get(title, "unknown")
    roles = infer_roles(title)
    original_pdf = f"resources/books_scan_pdf/{title}.pdf"
    ocr_pdf = f"resources/books_ocr_pdf/{title}_ocr.pdf"

    lines.append(f"  - id: {title}")
    lines.append(f"    title: {title}")
    lines.append(f"    file: {path}")
    lines.append(f"    original_pdf: {original_pdf}")
    lines.append(f"    ocr_pdf: {ocr_pdf}")
    lines.append(f"    format: ocr_cleaned_txt")
    lines.append(f"    quality: {q}")
    lines.append(f"    priority: {2 if q == 'B' else 3}")
    lines.append(f"    role:")
    lines.append(yaml_list(roles, indent=6))
    lines.append(f"    note: OCR 清洗文本，核心条文引用前建议对照原 PDF 复核。")

MANIFEST.write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"Manifest saved to: {MANIFEST}")
