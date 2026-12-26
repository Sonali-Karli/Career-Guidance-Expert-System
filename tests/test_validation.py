from modules.validation import validate_profile


def test_profile_score_range_depends_on_score_type():
    profile = {"full_name": "Student", "education_level": "BCA",
               "score_type": "CGPA", "score": 9.5}
    assert validate_profile(profile) == []
    profile["score"] = 95
    assert "CGPA must be between 0 and 10." in validate_profile(profile)
    profile["score_type"] = "Percentage"
    assert validate_profile(profile) == []


def test_profile_requires_name_but_allows_optional_score():
    assert "Enter your full name." in validate_profile({
        "full_name": " ", "education_level": "BCA", "score": None
    })
    assert validate_profile({"full_name": "Student", "education_level": "BCA"}) == []
