"""Transparent, JSON-driven forward-chaining expert system."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

LEVELS = {"Very Low": 1, "Low": 2, "Medium": 3, "High": 4, "Very High": 5}
MINIMUM_RECOMMENDATION_SCORE = 35


def load_rules(path: Path) -> list[dict[str, Any]]:
    with path.open(encoding="utf-8") as file:
        rules = json.load(file)
    if not isinstance(rules, list):
        raise ValueError("The rules knowledge base must be a JSON list.")
    return rules


def _evaluate_condition(condition: dict[str, Any], facts: dict[str, Any]) -> dict[str, Any]:
    key = condition["fact"]
    expected = condition.get("value")
    actual = facts.get(key)
    operator = condition.get("operator", "eq")
    if actual is None:
        status = "unknown"
        matched = False
    elif operator == "gte":
        matched = LEVELS.get(actual, 0) >= LEVELS.get(expected, 0)
        status = "matched" if matched else "not_matched"
    elif operator == "eq":
        matched = actual == expected
        status = "matched" if matched else "not_matched"
    elif operator == "contains":
        matched = isinstance(actual, (list, tuple, set)) and expected in actual
        status = "matched" if matched else "not_matched"
    else:
        raise ValueError(f"Unsupported condition operator: {operator}")
    return {
        "fact": key,
        "operator": operator,
        "expected": expected,
        "actual": actual,
        "status": status,
        "matched": matched,
    }


def run_inference(
    facts: dict[str, Any],
    rules: list[dict[str, Any]],
    minimum_score: int = MINIMUM_RECOMMENDATION_SCORE,
) -> dict[str, Any]:
    """Evaluate rules until forward chaining derives no new career conclusions.

    Unknown facts remain unknown and never count as negative evidence. Rules fire
    only when every condition is known and true. Conclusions are deduplicated.
    """
    working_facts = {key: value for key, value in facts.items() if value is not None}
    traces_by_rule: dict[str, dict[str, Any]] = {}
    fired_ids: set[str] = set()
    derived: dict[str, list[str]] = {}
    changed = True

    while changed:
        changed = False
        for rule in rules:
            if rule["id"] in fired_ids:
                continue
            evaluations = [
                _evaluate_condition(condition, working_facts)
                for condition in rule["conditions"]
            ]
            fired = bool(evaluations) and all(item["matched"] for item in evaluations)
            trace_item = {
                "rule_id": rule["id"],
                "career_id": rule["career_id"],
                "label": rule["label"],
                "conditions": evaluations,
                "fired": fired,
                "conclusion": rule["conclusion"],
            }
            traces_by_rule[rule["id"]] = trace_item
            if fired:
                fired_ids.add(rule["id"])
                career_id = rule["career_id"]
                derived.setdefault(career_id, []).append(rule["id"])
                conclusion = rule["conclusion"]
                if conclusion not in working_facts.get("recommended_careers", []):
                    working_facts.setdefault("recommended_careers", []).append(conclusion)
                    changed = True

    from modules.scoring import score_careers

    traces = [traces_by_rule[rule["id"]] for rule in rules]
    scores = score_careers(rules, traces, facts)
    ranked = sorted(
        ({"career_id": career_id, **result} for career_id, result in scores.items()),
        key=lambda item: (-item["score"], item["career_id"]),
    )
    recommendations = [
        item for item in ranked if item["matched_rules"] and item["score"] >= minimum_score
    ]
    return {
        "facts": working_facts,
        "recommendations": recommendations,
        "all_scores": ranked,
        "derived_conclusions": derived,
        "trace": traces,
        "fired_rule_ids": sorted(fired_ids),
        "sufficient_evidence": bool(recommendations),
        "conflict_resolution": (
            "Careers are ranked by the share of assessed, distinct facts in their "
            "documented rules that supported at least one fired rule. Missing facts "
            "are excluded and reused facts count once. "
            f"Only scores of {minimum_score}% or higher are recommended. "
            "Ties are resolved alphabetically by career ID."
        ),
    }
