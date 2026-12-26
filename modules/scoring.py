"""Transparent scoring from distinct assessment facts used by production rules."""

from __future__ import annotations

from typing import Any


def score_careers(
    rules: list[dict[str, Any]],
    trace: list[dict[str, Any]],
    facts: dict[str, Any] | None = None,
) -> dict[str, dict[str, Any]]:
    """Score coverage of distinct career-related facts, counting each fact once.

    A fact reused by multiple fired rules is credited once. Missing facts are
    excluded from the denominator, not counted as negative evidence. Score is
    the share of assessed, distinct facts in the career's rules that support at
    least one fired rule. It is not a success probability.
    """
    total_facts: dict[str, set[str]] = {}
    matched_facts: dict[str, set[str]] = {}
    fired_by_career: dict[str, list[str]] = {}
    rule_by_id = {rule["id"]: rule for rule in rules}
    if facts is None:
        facts = {
            condition["fact"]: condition["actual"]
            for item in trace
            for condition in item.get("conditions", [])
            if condition.get("actual") is not None
        }
    assessed_facts = {key for key, value in facts.items() if value is not None}
    for rule in rules:
        career_id = rule["career_id"]
        career_facts = {
            condition["fact"] for condition in rule["conditions"]
            if condition["fact"] in assessed_facts
        }
        total_facts.setdefault(career_id, set()).update(career_facts)
    for item in trace:
        if item["fired"]:
            career_id = item["career_id"]
            matched_facts.setdefault(career_id, set()).update(
                condition["fact"]
                for condition in rule_by_id[item["rule_id"]]["conditions"]
                if condition["fact"] in assessed_facts
            )
            fired_by_career.setdefault(career_id, []).append(item["rule_id"])
    output: dict[str, dict[str, Any]] = {}
    for career_id, possible_facts in total_facts.items():
        supported = matched_facts.get(career_id, set())
        total = len(possible_facts)
        matched = len(supported)
        rule_ids = fired_by_career.get(career_id, [])
        output[career_id] = {
            "score": round(matched * 100 / total) if total else 0,
            "matched_facts": matched,
            "total_facts": total,
            "matched_rules": rule_ids,
            "explanation": (
                f"{matched} of {total} assessed, distinct facts used in this career's "
                "rules supported at least one fired rule. Reused facts count once; "
                "missing facts are excluded, and this is not a probability of career success."
            ),
            "rule_labels": [rule_by_id[rule_id]["label"] for rule_id in rule_ids],
        }
    return output
