#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Utilities for casebook plate hashing and relation detection."""

from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime
from typing import Any


RELATION_INDEPENDENT = "independent"
RELATION_METHOD_VARIANT = "method_variant"
RELATION_QUESTION_VARIANT = "question_variant"
RELATION_FOLLOW_UP = "follow_up_question"
RELATION_DUPLICATE = "duplicate"


def _pick(mapping: dict[str, Any], *keys: str) -> Any:
    for key in keys:
        if key in mapping and mapping[key] not in (None, ""):
            return mapping[key]
    return ""


def _clean(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, (dict, list)):
        value = json.dumps(value, ensure_ascii=False, sort_keys=True)
    text = str(value).strip()
    text = text.replace("，", ",").replace("、", ",").replace("；", ";")
    text = re.sub(r"\s+", "", text)
    return text


def _as_list(value: Any) -> list[Any]:
    if value is None or value == "":
        return []
    if isinstance(value, list):
        return value
    if isinstance(value, tuple):
        return list(value)
    if isinstance(value, str):
        parts = [p.strip() for p in re.split(r"[\n;；]+", value) if p.strip()]
        return parts or [value]
    return [value]


def _lesson_key(item: Any) -> str:
    if isinstance(item, dict):
        position = _pick(item, "position", "name", "课", "传", "label")
        text = _pick(item, "text", "body", "lesson", "transmission", "干支", "branch")
        general = _pick(item, "general", "heavenly_general", "天将")
        relation = _pick(item, "relation", "six_relative", "六亲")
        return "|".join(_clean(p) for p in (position, text, general, relation) if _clean(p))
    return _clean(item)


def _lesson_type_list(value: Any) -> list[str]:
    items: list[str] = []
    for item in _as_list(value):
        if isinstance(item, str):
            items.extend(p for p in re.split(r"[,，、;；\s]+", item) if p)
        else:
            items.append(_clean(item))
    return sorted(set(_clean(item) for item in items if _clean(item)))


def _extract_generals(plate: dict[str, Any]) -> list[str]:
    explicit = _as_list(_pick(plate, "heavenly_generals", "tianjiang", "天将"))
    generals: list[str] = [_clean(item) for item in explicit if _clean(item)]
    if generals:
        return generals
    for field in ("four_lessons", "四课", "three_transmissions", "三传"):
        for item in _as_list(plate.get(field)):
            if isinstance(item, dict):
                general = _pick(item, "general", "heavenly_general", "天将")
                if general:
                    generals.append(_clean(general))
    return generals


def normalize_plate(case: dict[str, Any]) -> dict[str, Any]:
    """Return the canonical plate fields used for deduplication."""
    plate = case.get("plate") or case.get("课盘") or {}
    if not isinstance(plate, dict):
        raise ValueError("case.plate must be an object")

    four_lessons = _as_list(_pick(plate, "four_lessons", "四课"))
    three_transmissions = _as_list(_pick(plate, "three_transmissions", "三传"))

    return {
        "day_pillar": _clean(_pick(plate, "day_pillar", "日柱", "day")),
        "hour_pillar": _clean(_pick(plate, "hour_pillar", "时柱", "hour")),
        "month_general": _clean(_pick(plate, "month_general", "月将")),
        "void": _clean(_pick(plate, "void", "旬空", "kongwang")),
        "four_lessons": [_lesson_key(item) for item in four_lessons],
        "three_transmissions": [_lesson_key(item) for item in three_transmissions],
        "heavenly_generals": _extract_generals(plate),
        "lesson_types": _lesson_type_list(_pick(plate, "lesson_types", "课体")),
    }


def compute_plate_hash(case: dict[str, Any]) -> str:
    canonical = normalize_plate(case)
    payload = json.dumps(canonical, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


def compute_topic_group(question: str | dict[str, Any]) -> str:
    if isinstance(question, dict):
        category = _clean(question.get("category", ""))
        question_text = _clean(question.get("question", ""))
    else:
        category = ""
        question_text = _clean(question)

    text = f"{category}{question_text}"
    lower_text = text.lower()
    if any(term in text for term in ("恋爱", "感情", "婚姻", "亲密", "破处", "发生关系", "脱单", "应晶晶")):
        return "relationship_intimacy"
    if any(term in lower_text for term in ("love", "relationship", "intimacy", "dating")):
        return "relationship_intimacy"
    if any(term in text for term in ("财", "钱", "收入", "投资")):
        return "wealth"
    if any(term in text for term in ("工作", "事业", "考试", "升职", "offer")):
        return "career_study"
    if any(term in text for term in ("疾病", "病", "健康")):
        return "health"
    return category or "general"


def _method_core(case: dict[str, Any]) -> str:
    method = case.get("method", "")
    if isinstance(method, dict):
        kind = _clean(_pick(method, "type", "active_time", "活时方式"))
        report_number = _clean(_pick(method, "report_number", "number", "报数"))
        active_hour = _clean(_pick(method, "active_hour", "占时", "活时"))
        random_seed = _clean(_pick(method, "random_seed", "随机值"))
    else:
        kind = _clean(method)
        report_number = ""
        active_hour = ""
        random_seed = ""

    if report_number or "报数" in kind:
        return f"report_number:{report_number}:{active_hour}"
    if random_seed or "随机" in kind:
        return f"random:{random_seed}:{active_hour}"
    return f"current_time:{active_hour}"


def _parse_hour(value: Any) -> str:
    text = str(value or "").strip()
    if not text:
        return ""
    normalized = text.replace("年", "-").replace("月", "-").replace("日", "")
    normalized = normalized.replace("时", ":").replace("分", "")
    normalized = normalized.replace("/", "-").replace("T", " ")
    normalized = re.sub(r"\s+", " ", normalized)
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%d %H", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(normalized[:19], fmt).strftime("%Y-%m-%d %H")
        except ValueError:
            pass
    match = re.match(r"(\d{4}-\d{2}-\d{2})\s+(\d{1,2})", normalized)
    if match:
        return f"{match.group(1)} {int(match.group(2)):02d}"
    return text[:13]


def _same_hour(new_case: dict[str, Any], existing_case: dict[str, Any]) -> bool:
    return _parse_hour(new_case.get("qike_time")) == _parse_hour(existing_case.get("qike_time"))


def detect_case_relation(new_case: dict[str, Any], existing_case: dict[str, Any]) -> str:
    new_hash = new_case.get("plate_hash") or compute_plate_hash(new_case)
    existing_hash = existing_case.get("plate_hash") or compute_plate_hash(existing_case)
    if new_hash != existing_hash:
        return RELATION_INDEPENDENT

    if new_case.get("case_id") and new_case.get("case_id") == existing_case.get("case_id"):
        return RELATION_DUPLICATE

    same_question = _clean(new_case.get("question")) == _clean(existing_case.get("question"))
    same_method = _method_core(new_case) == _method_core(existing_case)

    if same_question and same_method:
        return RELATION_DUPLICATE
    if not same_method:
        return RELATION_METHOD_VARIANT
    if compute_topic_group(new_case) == compute_topic_group(existing_case) and _same_hour(new_case, existing_case):
        return RELATION_FOLLOW_UP
    if not same_question:
        return RELATION_QUESTION_VARIANT
    return RELATION_DUPLICATE


def relation_participates_in_weighting(relation: str) -> bool:
    return relation == "primary_case"
