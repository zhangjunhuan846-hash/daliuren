#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
汇总案例学习状态。
用法：
python scripts/summarize_learning.py
"""

from pathlib import Path
import json
from collections import Counter, defaultdict

ROOT = Path(__file__).resolve().parents[1]
CASEBOOK = ROOT / "memory" / "casebook.jsonl"
FEEDBACK = ROOT / "memory" / "feedback_log.jsonl"

def read_jsonl(path):
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]

def main():
    cases = read_jsonl(CASEBOOK)
    fbs = read_jsonl(FEEDBACK)

    print("案例总数：", len(cases))
    print("反馈总数：", len(fbs))

    topics = Counter()
    outcomes = Counter()
    lesson_types = Counter()
    for c in cases:
        topic = c.get("topic", {}).get("category") or c.get("topic_category") or "unknown"
        topics[topic] += 1
        outcome = c.get("outcome", {}).get("status") or c.get("outcome_status") or "unknown"
        outcomes[outcome] += 1
        lt = c.get("lesson", {}).get("lesson_type") or c.get("lesson_signature", {}).get("lesson_type") or "unknown"
        lesson_types[lt] += 1

    print("\n占事类型：")
    for k, v in topics.most_common():
        print(f"- {k}: {v}")

    print("\n结果状态：")
    for k, v in outcomes.most_common():
        print(f"- {k}: {v}")

    print("\n课体分布：")
    for k, v in lesson_types.most_common():
        print(f"- {k}: {v}")

if __name__ == "__main__":
    main()
