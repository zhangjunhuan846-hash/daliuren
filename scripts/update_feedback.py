#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Record feedback for a case without changing rule weights."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CASEBOOK = ROOT / "memory" / "casebook.jsonl"
FEEDBACK_LOG = ROOT / "memory" / "feedback_log.jsonl"


def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_jsonl(path: Path, records: list[dict]) -> None:
    body = "\n".join(json.dumps(record, ensure_ascii=False, sort_keys=True) for record in records)
    path.write_text(body + ("\n" if body else ""), encoding="utf-8")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="Append feedback for a case without changing rule weights.")
    parser.add_argument("--case-id", required=True)
    parser.add_argument("--outcome", required=True, choices=["应验", "未验", "部分应验", "待观察"])
    parser.add_argument("--feedback-text", required=True)
    parser.add_argument("--date", default=datetime.now().date().isoformat())
    args = parser.parse_args()

    cases = read_jsonl(CASEBOOK)
    target = None
    for case in cases:
        if case.get("case_id") == args.case_id:
            target = case
            break

    if target is None:
        print(f"Case not found: {args.case_id}")
        return 1

    feedback = {
        "feedback_id": "FB-" + datetime.now().strftime("%Y%m%d-%H%M%S"),
        "case_id": args.case_id,
        "outcome": args.outcome,
        "feedback_text": args.feedback_text,
        "date": args.date,
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "rule_weight_updated": False,
    }

    FEEDBACK_LOG.parent.mkdir(parents=True, exist_ok=True)
    with FEEDBACK_LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(feedback, ensure_ascii=False, sort_keys=True) + "\n")

    target.setdefault("feedback", [])
    if isinstance(target["feedback"], dict):
        target["feedback"] = [target["feedback"]]
    target["feedback"].append(feedback)
    target["last_outcome"] = args.outcome
    target["last_feedback_date"] = args.date
    write_jsonl(CASEBOOK, cases)

    print("===== FEEDBACK REPORT =====")
    print(f"Case ID: {args.case_id}")
    print(f"Outcome: {args.outcome}")
    print(f"Feedback log: {FEEDBACK_LOG}")
    print("Rule weight updated: False")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
