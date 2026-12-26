"""Input validation shared by the profile and assessment workflows."""

from __future__ import annotations


def validate_profile(profile: dict) -> list[str]:
    errors = []
    if not profile.get("full_name", "").strip():
        errors.append("Enter your full name.")
    if not profile.get("education_level"):
        errors.append("Select an education level.")
    score_type = profile.get("score_type", "CGPA")
    score = profile.get("score")
    if score not in (None, ""):
        try:
            numeric_score = float(score)
        except (TypeError, ValueError):
            errors.append("Enter a valid numeric CGPA or percentage.")
        else:
            lower, upper = (0, 10) if score_type == "CGPA" else (0, 100)
            if not lower <= numeric_score <= upper:
                errors.append(f"{score_type} must be between {lower} and {upper}.")
    return errors

