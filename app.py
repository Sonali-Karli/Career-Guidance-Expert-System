import sqlite3

import streamlit as st

from config import APP_NAME, DB_PATH, ROOT_DIR
from modules.database import get_profile, initialize_database

st.set_page_config(page_title=APP_NAME, page_icon="🧭", layout="wide", initial_sidebar_state="auto")
css_path = ROOT_DIR / "assets" / "styles.css"
st.markdown(f"<style>{css_path.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)

try:
    initialize_database(DB_PATH)
except sqlite3.Error as exc:
    st.error(f"Could not initialize the local assessment database: {exc}")
    st.stop()

if not st.session_state.get("profile_loaded"):
    try:
        st.session_state["profile"] = get_profile(DB_PATH)
    except (sqlite3.Error, ValueError) as exc:
        st.error(f"Could not load the saved student profile: {exc}")
        st.stop()
    st.session_state["profile_loaded"] = True
st.session_state.setdefault("page", "Home")
st.session_state.setdefault("answers", {})
st.session_state.setdefault("assessment_stage", "questions")
st.session_state.setdefault("assessment_section", 0)

pages = {
    "Home": "ui_pages.home",
    "Student Profile": "ui_pages.profile",
    "Assessment": "ui_pages.assessment",
    "Results": "ui_pages.results",
    "Career Details": "ui_pages.career",
    "Roadmap": "ui_pages.career",
    "AI Reasoning": "ui_pages.reasoning",
    "Career Comparison": "ui_pages.career",
    "History": "ui_pages.history",
    "About": "ui_pages.about",
}
labels = list(pages)
st.session_state.setdefault("page", "Home")

with st.sidebar:
    st.markdown("## ◉ CareerGuide AI")
    st.caption("Traditional AI career explorer")
    if st.session_state.pop("pending_navigation", False):
        st.session_state["sidebar_page"] = st.session_state["page"]
    st.session_state.setdefault("sidebar_page", st.session_state["page"])
    current = st.radio("Navigation", labels, key="sidebar_page", label_visibility="collapsed")

if st.session_state["page"] != current:
    st.session_state["page"] = current
module_name = pages[current]

if current == "Career Details":
    from ui_pages.career import render_details
    render_details()
elif current == "Roadmap":
    from ui_pages.career import render_roadmap
    render_roadmap()
elif current == "Career Comparison":
    from ui_pages.career import render_comparison
    render_comparison()
else:
    module = __import__(module_name, fromlist=["render"])
    module.render()
