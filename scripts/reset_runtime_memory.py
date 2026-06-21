#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Reset private runtime memory to prevent historical case contamination.

Usage:
  python scripts/reset_runtime_memory.py --dry-run
  python scripts/reset_runtime_memory.py --backup
  python scripts/reset_runtime_memory.py --force

By default, the script refuses to clear memory unless --backup or --force is used.
"""

from __future__ import annotations

import argparse
import datetime as _dt
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MEMORY = ROOT / "memory"
TARGET_FILES = [
    MEMORY / "casebook.jsonl",
    MEMORY / "feedback_log.jsonl",
]
INCOMING_DIR = MEMORY / "incoming_cases"


def count_lines(path: Path) -> int:
    if not path.exists():
        return 0
    return sum(1 for line in path.read_text(encoding="utf-8", errors="replace").splitlines() if line.strip())


def backup_memory() -> Path:
    stamp = _dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    backup_dir = ROOT / "memory_backups" / f"memory_backup_{stamp}"
    backup_dir.mkdir(parents=True, exist_ok=True)
    for path in TARGET_FILES:
        if path.exists():
            shutil.copy2(path, backup_dir / path.name)
    if INCOMING_DIR.exists():
        dst = backup_dir / "incoming_cases"
        shutil.copytree(INCOMING_DIR, dst, ignore=shutil.ignore_patterns(".gitkeep"), dirs_exist_ok=True)
    return backup_dir


def reset_memory() -> None:
    MEMORY.mkdir(exist_ok=True)
    for path in TARGET_FILES:
        path.write_text("", encoding="utf-8")
    INCOMING_DIR.mkdir(exist_ok=True)
    for path in INCOMING_DIR.glob("*.json"):
        path.unlink()
    (INCOMING_DIR / ".gitkeep").touch()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true", help="Only show what would be cleared.")
    parser.add_argument("--backup", action="store_true", help="Backup memory before clearing.")
    parser.add_argument("--force", action="store_true", help="Clear without backup.")
    args = parser.parse_args()

    print("Runtime memory reset preview")
    for path in TARGET_FILES:
        print(f"- {path.relative_to(ROOT)}: {count_lines(path)} non-empty lines")
    incoming_count = len(list(INCOMING_DIR.glob("*.json"))) if INCOMING_DIR.exists() else 0
    print(f"- memory/incoming_cases/*.json: {incoming_count} files")

    if args.dry_run:
        print("Dry run only. No files changed.")
        return 0

    if not args.backup and not args.force:
        print("Refusing to clear memory. Use --backup or --force.")
        return 2

    if args.backup:
        backup_dir = backup_memory()
        print(f"Backup created: {backup_dir.relative_to(ROOT)}")

    reset_memory()
    print("Runtime memory cleared. Fresh mode will no longer see old cases unless you manually restore them.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
