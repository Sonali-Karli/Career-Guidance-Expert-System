import streamlit as st
import plotly.express as px
import sqlite3

from config import DB_PATH
from modules.database import get_assessment
from modules.pdf_report import build_report
from ui_pages.common import get_careers, header, navigate, show_career_card


def render() -> None:
    header("Your Career Recommendations", "Your results come from rules matched to your assessment answers.")
    result = st.session_state.get("result")
    snapshot = st.session_state.get("assessment_snapshot")
    assessment_id = st.session_state.get("assessment_id")
    if not result and assessment_id:
        try:
            snapshot = get_assessment(DB_PATH, assessment_id)
        except (sqlite3.Error, ValueError) as exc:
            st.error(f"Could not load the saved assessment: {exc}")
            return
        if snapshot:
            result = snapshot["result"]
            st.session_state["result"] = result
            st.session_state["assessment_snapshot"] = snapshot
    if not result:
        st.info("Complete an assessment to see evidence-based recommendations.")
        if st.button("Start Assessment", type="primary"):
            navigate("Assessment")
        return
    careers = get_careers()
    if not result["sufficient_evidence"]:
        st.warning(result.get("insufficient_evidence_message", "There is not enough evidence for a confident ranking yet."))
        st.write("You can explore all career paths; no career was treated as a poor fit because of missing answers.")
    else:
        st.write("Each score represents the share of distinct assessment facts referenced by a career's rules "
                 "that supported at least one fired rule; missing facts are not counted as negative evidence. "
                 "It is not a probability of success.")
        recommendations = result["recommendations"]
        top = recommendations[:3]
        for rank, item in enumerate(top, 1):
            career = careers[item["career_id"]]
            st.markdown(f"#### {rank}. {career['icon']} {career['name']}  <span class='badge'>Rule match</span>",
                        unsafe_allow_html=True)
            show_career_card(career, item)
            st.progress(item["score"] / 100, text=f'{item["score"]}% evidence coverage')
            st.caption(item["explanation"])
            cols = st.columns(3)
            with cols[0]:
                if st.button("View Details", key=f'detail_{career["id"]}'):
                    st.session_state["selected_career"] = career["id"]
                    st.session_state["career_selector"] = career["id"]
                    navigate("Career Details")
            with cols[1]:
                if st.button("View Reasoning", key=f'reason_{career["id"]}'):
                    navigate("AI Reasoning")
            with cols[2]:
                if st.button("Compare Careers", key=f'compare_{career["id"]}'):
                    st.session_state["compare_careers"] = [career["id"]]
                    st.session_state["compare_selection"] = [career["id"]]
                    navigate("Career Comparison")
        others = recommendations[3:]
        if others:
            st.subheader("Other Suitable Careers")
            cols = st.columns(min(3, len(others)))
            for col, item in zip(cols, others):
                career = careers[item["career_id"]]
                with col:
                    st.markdown(f'<div class="card"><h4>{career["icon"]} {career["name"]}</h4>'
                                f'<span class="score">{item["score"]}%</span><p>{item["explanation"]}</p></div>',
                                unsafe_allow_html=True)
                    if st.button("View Details", key=f'other_{career["id"]}'):
                        st.session_state["selected_career"] = career["id"]
                        st.session_state["career_selector"] = career["id"]
                        navigate("Career Details")
    score_rows = result.get("all_scores", [])
    if score_rows:
        chart_data = [{"Career": careers[item["career_id"]]["name"], "Evidence coverage": item["score"]}
                      for item in score_rows]
        st.subheader("Evidence coverage by career")
        fig = px.bar(chart_data, x="Career", y="Evidence coverage", color="Evidence coverage",
                     color_continuous_scale=["#b9c9f8", "#4d5ff3"], range_y=[0, 100])
        fig.update_layout(showlegend=False, margin=dict(t=15, b=15), plot_bgcolor="white")
        st.plotly_chart(fig, width="stretch")
    snapshot = snapshot or {"profile": {}, "answers": {}, "result": result}
    try:
        pdf_bytes = build_report(snapshot, careers)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        st.error(f"Could not generate the report: {exc}")
    else:
        st.download_button("Download Assessment PDF", pdf_bytes, "careerguide_assessment.pdf",
                           "application/pdf")
    if st.button("Retake Assessment"):
        st.session_state["answers"] = {}
        st.session_state["assessment_section"] = 0
        st.session_state["assessment_stage"] = "questions"
        navigate("Assessment")
