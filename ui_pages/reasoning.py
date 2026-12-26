import streamlit as st

from ui_pages.common import get_careers, header


def render() -> None:
    header("Why You Got These Recommendations?",
           "This explanation is generated from the exact facts and rule evaluations saved with your assessment.")
    result = st.session_state.get("result")
    if not result:
        st.info("Complete an assessment first to view its reasoning trace.")
        return
    careers = get_careers()
    st.markdown("#### Student facts used")
    facts = result.get("facts", {})
    if facts:
        st.dataframe([{"Fact": key.replace("_", " ").title(), "Answer": value}
                      for key, value in facts.items() if key != "recommended_careers"],
                     hide_index=True, width="stretch")
    else:
        st.write("No facts were available.")
    for item in result.get("recommendations", []):
        career = careers[item["career_id"]]
        rule_traces = [trace for trace in result["trace"] if trace["career_id"] == item["career_id"]]
        with st.expander(f'{career["icon"]} {career["name"]} — {item["score"]}% evidence coverage', expanded=True):
            st.write(f'Conclusion: {career["name"]} was supported by {len(item["matched_rules"])} fired production rule(s).')
            st.caption(item["explanation"])
            for trace in rule_traces:
                st.markdown(f'**Rule {trace["rule_id"]}: {trace["label"]}**')
                st.code("IF " + "\nAND ".join(
                    f'{condition["fact"]} {condition["operator"]} {condition["expected"]}'
                    for condition in trace["conditions"]
                ) + f'\nTHEN {trace["conclusion"]}')
                for condition in trace["conditions"]:
                    actual = condition["actual"] if condition["actual"] is not None else "Not assessed"
                    outcome = {"matched": "Matched", "not_matched": "Not matched", "unknown": "Unknown"}[condition["status"]]
                    st.write(f'- {condition["fact"]}: expected {condition["operator"]} {condition["expected"]}; '
                             f'actual {actual} — **{outcome}**')
                st.success("Rule fired.") if trace["fired"] else st.info("Rule did not fire.")
    st.markdown("#### Conflict resolution")
    st.write(result.get("conflict_resolution", "No ranking was possible from the available facts."))
    st.caption("A rule that did not fire is not evidence against a student; missing answers remain unknown.")
