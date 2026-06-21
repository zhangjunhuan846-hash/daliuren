#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
根据反馈更新 feedback_log、casebook 和 version_log。
规则权重暂采用人工复盘更新；脚本会记录建议调整项。
用法：
python scripts/update_from_feedback.py examples/sample_feedback.json
"""

from pathlib import Path
import json
import sys
import datetime

ROOT = Path(__file__).resolve().parents[1]
CASEBOOK = ROOT / "memory" / "casebook.jsonl"
FEEDBACK = ROOT / "memory" / "feedback_log.jsonl"
VERSION = ROOT / "memory" / "version_log.md"

def read_jsonl(path):
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]

def write_jsonl(path, records):
    path.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in records) + ("\n" if records else ""), encoding="utf-8")

def main():
    if len(sys.argv) < 2:
        print("用法：python scripts/update_from_feedback.py feedback.json")
        return
    fb_path = Path(sys.argv[1])
    fb = json.loads(fb_path.read_text(encoding="utf-8"))
    fb.setdefault("feedback_date", datetime.datetime.now().isoformat())
    fb.setdefault("feedback_id", "FB-" + datetime.datetime.now().strftime("%Y%m%d-%H%M%S"))

    with FEEDBACK.open("a", encoding="utf-8") as f:
        f.write(json.dumps(fb, ensure_ascii=False) + "\n")

    cases = read_jsonl(CASEBOOK)
    for case in cases:
        if case.get("case_id") == fb.get("case_id"):
            case.setdefault("outcome", {})
            case["outcome"]["status"] = "verified"
            case["outcome"]["actual_result"] = fb.get("actual_result", "")
            case["outcome"]["feedback_date"] = fb["feedback_date"]
            case["outcome"]["accuracy_notes"] = fb.get("summary", "")
    write_jsonl(CASEBOOK, cases)

    entry = f"""
## {fb['feedback_date']} 案例 {fb.get('case_id')} 反馈更新

- 反馈 ID：{fb['feedback_id']}
- 实际结果：{fb.get('actual_result', '')}
- 命中判断：{'; '.join(fb.get('matched_predictions', []))}
- 漏判：{'; '.join(fb.get('missed_predictions', []))}
- 错判：{'; '.join(fb.get('wrong_predictions', []))}
- 可能错因：{'; '.join(fb.get('possible_error_sources', []))}
- 复盘摘要：{fb.get('summary', '')}
- 建议规则更新：{json.dumps(fb.get('rule_updates', []), ensure_ascii=False)}

"""
    with VERSION.open("a", encoding="utf-8") as f:
        f.write(entry)

    print(f"已记录反馈：{fb['feedback_id']}")

if __name__ == "__main__":
    main()
