from modules.inference_engine import run_inference
from config import CAREERS_PATH, QUESTIONS_PATH, RULES_PATH
import json


def test_rules_require_all_known_conditions_and_forward_chain():
    rules = [
        {"id": "r1", "career_id": "software", "label": "First",
         "conditions": [{"fact": "coding", "operator": "gte", "value": "High"}],
         "conclusion": "recommend:software", "weight": 1},
        {"id": "r2", "career_id": "data", "label": "Derived",
         "conditions": [{"fact": "recommended_careers", "operator": "contains",
                         "value": "recommend:software"}],
         "conclusion": "recommend:data", "weight": 1},
    ]
    result = run_inference({"coding": "Very High"}, rules)
    assert result["fired_rule_ids"] == ["r1", "r2"]
    assert result["facts"]["recommended_careers"] == ["recommend:software", "recommend:data"]
    assert result["derived_conclusions"] == {"software": ["r1"], "data": ["r2"]}
    assert [item["career_id"] for item in result["recommendations"]] == ["software"]


def test_missing_facts_are_unknown_not_negative_and_do_not_fire():
    rules = [{"id": "r1", "career_id": "x", "label": "Needs two facts",
              "conditions": [
                  {"fact": "one", "operator": "gte", "value": "High"},
                  {"fact": "two", "operator": "gte", "value": "High"},
              ], "conclusion": "recommend:x", "weight": 1}]
    result = run_inference({"one": "Very High"}, rules)
    trace = result["trace"][0]
    assert trace["fired"] is False
    assert [condition["status"] for condition in trace["conditions"]] == ["matched", "unknown"]
    assert result["recommendations"] == []
    assert result["sufficient_evidence"] is False


def test_multiple_career_conclusions_and_tie_breaking():
    rules = [
        {"id": "b", "career_id": "z_career", "label": "Z",
         "conditions": [{"fact": "shared", "operator": "gte", "value": "High"}],
         "conclusion": "recommend:z", "weight": 1},
        {"id": "a", "career_id": "a_career", "label": "A",
         "conditions": [{"fact": "shared", "operator": "gte", "value": "High"}],
         "conclusion": "recommend:a", "weight": 1},
    ]
    result = run_inference({"shared": "High"}, rules)
    assert [item["career_id"] for item in result["recommendations"]] == ["a_career", "z_career"]


def test_conditions_are_recorded_for_rules_that_do_not_fire():
    rules = [{"id": "r1", "career_id": "x", "label": "No match",
              "conditions": [{"fact": "interest", "operator": "gte", "value": "High"}],
              "conclusion": "recommend:x", "weight": 1}]
    result = run_inference({"interest": "Low"}, rules)
    assert result["trace"][0]["conditions"][0]["status"] == "not_matched"
    assert result["trace"][0]["fired"] is False


def test_real_knowledge_base_changes_recommendation_with_answers():
    with CAREERS_PATH.open(encoding="utf-8") as file:
        careers = json.load(file)
    with QUESTIONS_PATH.open(encoding="utf-8") as file:
        questions = json.load(file)
    with RULES_PATH.open(encoding="utf-8") as file:
        rules = json.load(file)
    assert len(questions) >= 20
    assert len(careers) == 6
    software_answers = {question["id"]: "Low" for question in questions}
    software_answers.update({
        "programming_interest": "Very High",
        "building_applications": "Very High",
        "problem_solving": "High",
        "software_development_interest": "Very High",
        "debugging": "High",
    })
    design_answers = {question["id"]: "Low" for question in questions}
    design_answers.update({
        "creative_design": "Very High",
        "user_experience": "Very High",
        "designing_interfaces": "Very High",
        "communication": "High",
        "teamwork": "High",
        "preferred_activity": "Designing an interface",
    })
    software_result = run_inference(software_answers, rules)
    design_result = run_inference(design_answers, rules)
    assert software_result["recommendations"][0]["career_id"] == "software_developer"
    assert design_result["recommendations"][0]["career_id"] == "ui_ux_designer"
