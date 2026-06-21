#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Add a divination case with plate_hash deduplication."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

from case_utils import (
    RELATION_DUPLICATE,
    RELATION_FOLLOW_UP,
    RELATION_INDEPENDENT,
    RELATION_METHOD_VARIANT,
    RELATION_QUESTION_VARIANT,
    compute_plate_hash,
    compute_topic_group,
    detect_case_relation,
    normalize_plate,
)


ROOT = Path(__file__).resolve().parents[1]
CASEBOOK = ROOT / "memory" / "casebook.jsonl"


def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    records: list[dict] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            records.append(json.loads(line))
    return records


def write_jsonl(path: Path, records: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    body = "\n".join(json.dumps(record, ensure_ascii=False, sort_keys=True) for record in records)
    path.write_text(body + ("\n" if body else ""), encoding="utf-8")


def choose_primary_case(same_plate_cases: list[dict]) -> dict | None:
    for case in same_plate_cases:
        if case.get("case_relation") == "primary_case":
            return case
    return same_plate_cases[0] if same_plate_cases else None


def relation_label(relation: str) -> str:
    if relation == RELATION_METHOD_VARIANT:
        return "method_variant"
    if relation == RELATION_QUESTION_VARIANT:
        return "question_variant"
    if relation == RELATION_FOLLOW_UP:
        return "follow_up_question"
    if relation == RELATION_DUPLICATE:
        return "duplicate"
    return relation


def prepare_existing_cases(cases: list[dict]) -> bool:
    changed = False
    for case in cases:
        if case.get("plate") and not case.get("plate_hash"):
            case["plate_hash"] = compute_plate_hash(case)
            case["normalized_plate"] = normalize_plate(case)
            changed = True
        if case.get("question") and not case.get("topic_group"):
            case["topic_group"] = compute_topic_group(case)
            changed = True
    return changed


def is_reference_only_case(case: dict) -> bool:
    return (
        case.get("status") == "reference_only"
        or case.get("formal_reading") is False
        or case.get("unfilled_question") is True
    )


def add_case(input_path: Path) -> dict:
    data = json.loads(input_path.read_text(encoding="utf-8"))
    if not data.get("case_id"):
        data["case_id"] = "DLR-" + datetime.now().strftime("%Y%m%d-%H%M%S")

    data.setdefault("created_at", datetime.now().isoformat(timespec="seconds"))
    data["plate_hash"] = compute_plate_hash(data)
    data["normalized_plate"] = normalize_plate(data)
    data["topic_group"] = compute_topic_group(data)

    cases = read_jsonl(CASEBOOK)
    changed_existing = prepare_existing_cases(cases)
    same_plate_cases = [case for case in cases if case.get("plate_hash") == data["plate_hash"]]

    if not same_plate_cases:
        if is_reference_only_case(data):
            data["case_relation"] = "reference_only"
            data["case_role"] = "reference_case"
            data["participate_in_weighting"] = False
            data["weighting_role"] = "not_weighted_reference"
        else:
            data["case_relation"] = "primary_case"
            data["case_role"] = "primary_case"
            data["participate_in_weighting"] = True
            data["weighting_role"] = "primary"
        data["primary_case_id"] = data["case_id"]
        data["linked_case_ids"] = []
        cases.append(data)
        write_jsonl(CASEBOOK, cases)
        return {
            "written": True,
            "case": data,
            "relation": data["case_relation"],
            "primary_case_id": data["case_id"],
            "related_case_count": 0,
            "changed_existing": changed_existing,
        }

    primary = choose_primary_case(same_plate_cases)
    assert primary is not None

    relation = detect_case_relation(data, primary)
    if relation == RELATION_INDEPENDENT:
        relation = RELATION_QUESTION_VARIANT

    duplicate_match = None
    for case in same_plate_cases:
        if detect_case_relation(data, case) == RELATION_DUPLICATE:
            duplicate_match = case
            relation = RELATION_DUPLICATE
            break
        if relation != RELATION_METHOD_VARIANT and detect_case_relation(data, case) == RELATION_METHOD_VARIANT:
            relation = RELATION_METHOD_VARIANT

    if relation == RELATION_DUPLICATE:
        if changed_existing:
            write_jsonl(CASEBOOK, cases)
        return {
            "written": False,
            "case": data,
            "relation": RELATION_DUPLICATE,
            "primary_case_id": primary.get("case_id"),
            "duplicate_case_id": duplicate_match.get("case_id") if duplicate_match else "",
            "related_case_count": len(same_plate_cases),
            "changed_existing": changed_existing,
        }

    data["case_relation"] = relation_label(relation)
    data["case_role"] = "linked_case"
    data["primary_case_id"] = primary.get("primary_case_id") or primary.get("case_id")
    data["related_case_id"] = primary.get("case_id")
    data["participate_in_weighting"] = False
    data["weighting_role"] = "linked_only"

    linked_ids = set(primary.get("linked_case_ids", []))
    linked_ids.add(data["case_id"])
    primary["linked_case_ids"] = sorted(linked_ids)

    cases.append(data)
    write_jsonl(CASEBOOK, cases)
    return {
        "written": True,
        "case": data,
        "relation": data["case_relation"],
        "primary_case_id": data["primary_case_id"],
        "related_case_count": len(same_plate_cases),
        "changed_existing": changed_existing,
    }


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="Add a case to memory/casebook.jsonl with plate deduplication.")
    parser.add_argument("--input", required=True, help="Path to a case JSON file.")
    args = parser.parse_args()

    result = add_case(Path(args.input))
    case = result["case"]

    print("===== ADD CASE REPORT =====")
    print(f"Input case: {args.input}")
    print(f"Case ID: {case.get('case_id')}")
    print(f"Question: {case.get('question')}")
    print(f"Topic group: {case.get('topic_group')}")
    print(f"Plate hash: {case.get('plate_hash')}")
    print(f"Relation: {result.get('relation')}")
    print(f"Primary case ID: {result.get('primary_case_id')}")
    if result.get("duplicate_case_id"):
        print(f"Duplicate case ID: {result.get('duplicate_case_id')}")
    print(f"Written: {result.get('written')}")
    print(f"Participate in weighting: {case.get('participate_in_weighting', False)}")
    print(f"Weighting role: {case.get('weighting_role', 'duplicate_skipped' if not result.get('written') else '')}")
    print(f"Existing same-plate cases before write: {result.get('related_case_count')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
