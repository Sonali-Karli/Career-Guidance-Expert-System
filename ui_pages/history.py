from datetime import datetime
import sqlite3

import streamlit as st

from config import DB_PATH
from modules.database import clear_assessments, delete_assessment, list_assessments
from ui_pages.common import get_careers, header


def render() -> None:
    header("Assessment History", "Reopen a saved result or manage your locally stored assessment snapshots.")
    try:
        entries = list_assessments(DB_PATH)
    except (sqlite3.Error, ValueError) as exc:
        st.error(f"Could not load assessment history: {exc}")
        return
    if not entries:
        st.info("No saved assessments yet. Completed assessments will appear here.")
        return
    if st.button("Clear All History"):
        st.session_state["confirm_clear_history"] = True
    if st.session_state.get("confirm_clear_history"):
        st.warning("This permanently deletes all saved assessments from this device.")
        yes, no = st.columns(2)
        with yes:
            if st.button("Confirm clear history"):
                try:
                    clear_assessments(DB_PATH)
                except sqlite3.Error as exc:
                    st.error(f"Could not clear assessment history: {exc}")
                else:
                    st.session_state["confirm_clear_history"] = False
                    st.success("Assessment history cleared.")
                    st.rerun()
        with no:
            if st.button("Cancel clear history"):
                st.session_state["confirm_clear_history"] = False
                st.rerun()
    careers = get_careers()
    date_heading, profile_heading, answers_heading, career_heading, action_heading = st.columns(
        [2, 2, 1.5, 2, 1.5]
    )
    date_heading.markdown("**Date and time**")
    profile_heading.markdown("**Student profile**")
    answers_heading.markdown("**Answers**")
    career_heading.markdown("**Top career**")
    action_heading.markdown("**Actions**")
    for entry in entries:
        recommendation = entry["result"].get("recommendations", [])
        top = careers[recommendation[0]["career_id"]]["name"] if recommendation else "No confident match"
        profile = entry["profile"]
        try:
            timestamp = datetime.fromisoformat(entry["created_at"]).strftime("%b %d, %Y · %H:%M")
        except ValueError:
            timestamp = entry["created_at"]
        with st.container(border=True):
            col1, col2, col3, col4 = st.columns([2, 2, 2, 2])
            col1.write(timestamp)
            col2.write(profile.get("full_name") or "Profile not provided")
            col3.write(f'{len(entry["answers"])} answers')
            col4.write(top)
            open_col, delete_col = st.columns([1, 1])
            with open_col:
                if st.button("View", key=f'open_history_{entry["id"]}'):
                    st.session_state["assessment_id"] = entry["id"]
                    st.session_state["assessment_snapshot"] = entry
                    st.session_state["result"] = entry["result"]
                    st.session_state["profile"] = entry["profile"]
                    st.session_state["answers"] = entry["answers"]
                    st.session_state["selected_career"] = (
                        recommendation[0]["career_id"] if recommendation else None
                    )
                    if recommendation:
                        st.session_state["career_selector"] = recommendation[0]["career_id"]
                    st.session_state["page"] = "Results"
                    st.session_state["pending_navigation"] = True
                    st.rerun()
            with delete_col:
                if st.button("Delete", key=f'delete_history_{entry["id"]}'):
                    st.session_state["confirm_delete_history"] = entry["id"]
        if st.session_state.get("confirm_delete_history") == entry["id"]:
            st.warning(f"Delete the assessment from {timestamp}?")
            yes, no = st.columns(2)
            with yes:
                if st.button("Confirm delete", key=f'confirm_delete_{entry["id"]}'):
                    try:
                        delete_assessment(DB_PATH, entry["id"])
                    except sqlite3.Error as exc:
                        st.error(f"Could not delete this assessment: {exc}")
                    else:
                        st.session_state.pop("confirm_delete_history", None)
                        st.rerun()
            with no:
                if st.button("Cancel delete", key=f'cancel_delete_{entry["id"]}'):
                    st.session_state.pop("confirm_delete_history", None)
                    st.rerun()
