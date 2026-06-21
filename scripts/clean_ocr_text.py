from pathlib import Path
import re
import sys
from collections import Counter

COMMON_REPLACEMENTS = {
    # 标点与控制符
    "\f": "\n",
    "﹐": "，",
    "﹕": "：",
    "﹒": ".",
    "﹣": "-",
    "﹔": "；",
    "﹖": "？",
    "﹗": "！",
    "．": ".",
    "、 ": "、",
    " ，": "，",
    " 。": "。",

    # 常见六壬 OCR 误识别
    "三傅": "三传",
    "三俱": "三传",
    "四棵": "四课",
    "四果": "四课",
    "贵入": "贵人",
    "用坤": "用神",
    "元武": "玄武",
    "句陈": "勾陈",
    "腾蛇": "螣蛇",
    "青龍": "青龙",
    "白處": "白虎",
    "空亡 ": "空亡",

    # 壬归里目前观察到的疑似错字
    "八耆": "八煞",
    "王归": "壬归",
    "壬掃": "壬归",
}

PROTECT_TERMS = [
    "四课", "三传", "发用", "初传", "中传", "末传",
    "日干", "日支", "干上", "支上",
    "贵人", "月将", "占时", "空亡", "用神",
    "青龙", "朱雀", "勾陈", "六合", "螣蛇",
    "白虎", "太常", "玄武", "太阴", "天后", "天空"
]


def clean_text(text: str) -> str:
    # 去掉汉字之间的空格：三 传 -> 三传
    text = re.sub(r"(?<=[\u4e00-\u9fff])\s+(?=[\u4e00-\u9fff])", "", text)

    # 去掉全角空格
    text = text.replace("\u3000", " ")

    # 常见替换
    for old, new in COMMON_REPLACEMENTS.items():
        text = text.replace(old, new)

    # 清理孤立乱码行：符号多、汉字少的短行
    cleaned_lines = []
    for line in text.splitlines():
        raw = line.strip()
        if not raw:
            cleaned_lines.append("")
            continue

        chinese_count = len(re.findall(r"[\u4e00-\u9fff]", raw))
        symbol_count = len(re.findall(r"[^\u4e00-\u9fffA-Za-z0-9，。！？；：、“”‘’（）《》\[\]\(\)\.\-\s]", raw))

        # 很短且基本是乱码符号的行删除
        if len(raw) <= 12 and chinese_count <= 2 and symbol_count >= 3:
            continue

        cleaned_lines.append(raw)

    text = "\n".join(cleaned_lines)

    # 清理连续空行
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip() + "\n"


def report_terms(text: str):
    print("===== Term hits after cleaning =====")
    for term in PROTECT_TERMS:
        print(f"{term}: {text.count(term)}")

    print("\n===== Remaining suspicious patterns =====")
    suspicious = ["三俱", "三傅", "四棵", "四果", "贵入", "王归", "元武", "句陈", "八耆", "﹩", "@", "eeee"]
    for s in suspicious:
        c = text.count(s)
        if c:
            print(f"{s}: {c}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python scripts/clean_ocr_text.py input.txt output.txt")
        sys.exit(1)

    inp = Path(sys.argv[1])
    out = Path(sys.argv[2])

    text = inp.read_text(encoding="utf-8", errors="ignore")
    cleaned = clean_text(text)

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(cleaned, encoding="utf-8")

    print(f"Saved cleaned text to: {out}")
    report_terms(cleaned)
