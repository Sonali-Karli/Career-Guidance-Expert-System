from modules.scoring import score_careers


def test_reused_fact_counts_only_once_and_score_is_not_a_probability():
    rules = [
        {"id": "one", "career_id": "dev", "label": "One",
         "conditions": [{"fact": "coding", "operator": "gte", "value": "High"},
                        {"fact": "debugging", "operator": "gte", "value": "High"}]},
        {"id": "two", "career_id": "dev", "label": "Two",
         "conditions": [{"fact": "coding", "operator": "gte", "value": "High"},
                        {"fact": "apps", "operator": "gte", "value": "High"}]},
    ]
    trace = [
        {"rule_id": "one", "career_id": "dev", "fired": True},
        {"rule_id": "two", "career_id": "dev", "fired": True},
    ]
    result = score_careers(
        rules, trace, {"coding": "High", "debugging": "High", "apps": "High"}
    )["dev"]
    assert result["total_facts"] == 3
    assert result["matched_facts"] == 3
    assert result["score"] == 100
    assert "not a probability" in result["explanation"]


def test_missing_fact_does_not_lower_score_denominator():
    rules = [{"id": "rule", "career_id": "dev", "label": "Build",
              "conditions": [
                  {"fact": "coding", "operator": "gte", "value": "High"},
                  {"fact": "apps", "operator": "gte", "value": "High"},
                  {"fact": "debugging", "operator": "gte", "value": "High"},
              ]}]
    trace = [{"rule_id": "rule", "career_id": "dev", "fired": True}]
    result = score_careers(rules, trace, {
        "coding": "High", "apps": "High", "debugging": None,
    })["dev"]
    assert result["score"] == 100
    assert result["total_facts"] == 2
