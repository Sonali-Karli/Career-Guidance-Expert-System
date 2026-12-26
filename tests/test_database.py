from modules.database import (
    clear_assessments, delete_assessment, get_assessment, get_profile,
    initialize_database, list_assessments, save_assessment, save_profile,
)


def test_database_profile_assessment_history_and_deletion(tmp_path):
    db_path = tmp_path / "test.sqlite"
    initialize_database(db_path)
    profile = {"full_name": "O'Brien & Co.", "skills": ["Python"]}
    result = {"recommendations": [], "trace": [{"fired": False}]}
    save_profile(db_path, profile)
    assert get_profile(db_path) == profile
    assessment_id = save_assessment(db_path, profile, {"q1": "High"}, result)
    loaded = get_assessment(db_path, assessment_id)
    assert loaded and loaded["answers"] == {"q1": "High"}
    assert loaded["result"] == result
    assert len(list_assessments(db_path)) == 1
    assert delete_assessment(db_path, assessment_id) is True
    assert delete_assessment(db_path, assessment_id) is False
    assert list_assessments(db_path) == []


def test_database_initialization_is_repeatable_and_clear_history(tmp_path):
    path = tmp_path / "test.sqlite"
    initialize_database(path)
    initialize_database(path)
    save_assessment(path, {}, {}, {})
    save_assessment(path, {}, {}, {})
    assert clear_assessments(path) == 2
    assert list_assessments(path) == []
