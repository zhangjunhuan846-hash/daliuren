#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Print a compact overview of memory/casebook.jsonl."""

from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CASEBOOK = ROOT / "memory" / "casebook.jsonl"


def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def clip(text: object, width: int = 28) -> str:
    value = str(text or "")
    return value if len(value) <= width else value[: width - 1] + "…"


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    cases = read_jsonl(CASEBOOK)
    print(f"Casebook: {CASEBOOK}")
    print(f"Total cases: {len(cases)}")
    print()
    if not cases:
        return 0

    header = [
        "case_id",
        "question",
        "status",
        "plate_hash",
        "case_relation",
        "primary_case_id",
        "weighting",
    ]
    print("\t".join(header))
    for case in cases:
        print(
            "\t".join(
                [
                    clip(case.get("case_id"), 36),
                    clip(case.get("question"), 30),
                    clip(case.get("status"), 12),
                    clip(case.get("plate_hash"), 18),
                    clip(case.get("case_relation"), 20),
                    clip(case.get("primary_case_id"), 36),
                    "yes" if case.get("participate_in_weighting") else "no",
                ]
            )
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
