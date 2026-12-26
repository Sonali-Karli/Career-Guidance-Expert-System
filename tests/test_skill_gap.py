from modules.skill_gap import analyze_skills


def test_unreported_skills_are_unassessed_not_assumed_missing():
    career = {
        "technical_skills": ["Python", "SQL"],
        "soft_skills": ["Communication"],
    }
    result = analyze_skills(career, ["Python"])
    assert result["reported"] == ["Python"]
    assert result["to_develop"] == []
    assert set(result["unassessed"]) == {"SQL", "Communication"}
