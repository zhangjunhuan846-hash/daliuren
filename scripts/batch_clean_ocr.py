from pathlib import Path
import subprocess
import sys

RAW_DIR = Path("resources/books_ocr_text")
OUT_DIR = Path("resources/books_corrected")
CLEAN_SCRIPT = Path("scripts/clean_ocr_text.py")

OUT_DIR.mkdir(parents=True, exist_ok=True)

raw_files = sorted(RAW_DIR.glob("*_ocr_raw.txt"))

if not raw_files:
    print(f"No raw OCR txt files found in {RAW_DIR}")
    sys.exit(1)

for raw in raw_files:
    name = raw.name.replace("_ocr_raw.txt", "")
    out = OUT_DIR / f"{name}.txt"

    if out.exists():
        print(f"SKIP cleaned exists: {out}")
        continue

    print(f"CLEAN: {raw} -> {out}")
    subprocess.run(
        [sys.executable, str(CLEAN_SCRIPT), str(raw), str(out)],
        check=True
    )

print("Batch cleaning finished.")
