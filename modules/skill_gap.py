"""Career-specific skill status and beginner learning suggestions."""

from __future__ import annotations


def analyze_skills(career: dict, reported_skills: list[str]) -> dict[str, list[str]]:
    reported = {skill.casefold() for skill in reported_skills}
    required = career.get("technical_skills", []) + career.get("soft_skills", [])
    def is_reported(skill: str) -> bool:
        alternatives = [part.strip().casefold() for part in skill.split(" or ")]
        return any(alternative in reported for alternative in alternatives)

    known = [skill for skill in required if is_reported(skill)]
    unassessed = [skill for skill in required if not is_reported(skill)]
    return {
        "reported": known,
        "to_develop": [],
        "unassessed": unassessed,
        "beginner_activities": [
            f"Complete a beginner-friendly exercise in {skill}."
            for skill in unassessed[:4]
        ],
    }
