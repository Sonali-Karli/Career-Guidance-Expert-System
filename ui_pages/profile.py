import streamlit as st
import sqlite3

from config import DB_PATH
from modules.database import delete_profile, save_profile
from modules.validation import validate_profile
from ui_pages.common import header, navigate

EDUCATION = ["Diploma", "B.E./B.Tech", "B.Sc.", "BCA", "M.E./M.Tech", "Other"]
BRANCHES = [
    "Computer Science", "Information Technology",
    "Artificial Intelligence and Data Science",
    "Electronics and Telecommunication", "Mechanical Engineering", "Other",
]
SKILLS = ["Python", "Java", "C++", "SQL", "HTML/CSS", "Git", "Data Analysis", "Networking", "Design"]


def render() -> None:
    header("Student Profile", "Add details to personalize your career exploration. CGPA is not used to exclude careers.")
    profile = st.session_state.get("profile") or {}
    if profile:
        st.caption("Your saved profile is loaded and can be edited below.")
    with st.form("profile_form"):
        name = st.text_input("Full name", value=profile.get("full_name", ""))
        c1, c2 = st.columns(2)
        with c1:
            education = st.selectbox("Education level", EDUCATION,
                index=EDUCATION.index(profile["education_level"]) if profile.get("education_level") in EDUCATION else 0)
            branch = st.selectbox("College branch", BRANCHES,
                index=BRANCHES.index(profile["branch"]) if profile.get("branch") in BRANCHES else 0)
            year = st.selectbox("Year of study", ["1st Year", "2nd Year", "3rd Year", "4th Year", "Other"],
                index=["1st Year", "2nd Year", "3rd Year", "4th Year", "Other"].index(profile["year_of_study"])
                if profile.get("year_of_study") in ["1st Year", "2nd Year", "3rd Year", "4th Year", "Other"] else 0)
        with c2:
            score_type = st.selectbox("Academic score type", ["CGPA", "Percentage"],
                index=["CGPA", "Percentage"].index(profile.get("score_type", "CGPA")))
            max_score = 10.0 if score_type == "CGPA" else 100.0
            score_value = profile.get("score")
            default_score = float(score_value or 0)
            if not 0 <= default_score <= max_score:
                default_score = 0.0
            include_score = st.checkbox("Include academic score", value=score_value is not None)
            score = st.number_input(score_type, min_value=0.0, max_value=max_score, value=default_score,
                                    step=0.1, disabled=not include_score)
            subjects = st.multiselect("Preferred subjects",
                ["Programming", "Mathematics", "Statistics", "Design", "Networks", "Security", "Research"],
                default=profile.get("preferred_subjects", []))
        skills = st.multiselect("Current technical skills (optional)", SKILLS, default=profile.get("skills", []))
        interests = st.multiselect("Interests (optional)",
            ["Software", "Data", "AI", "Cybersecurity", "Design", "Networking"],
            default=profile.get("interests", []))
        work_style = st.selectbox("Preferred work style", ["A balance of both", "Mostly independently", "In a collaborative team"],
            index=["A balance of both", "Mostly independently", "In a collaborative team"].index(
                profile.get("work_style", "A balance of both")))
        goals = st.text_area("Career goals (optional)", value=profile.get("career_goals", ""))
        save = st.form_submit_button("Update Profile" if profile else "Save Profile", type="primary")
    if save:
        updated = {
            "full_name": name.strip(), "education_level": education, "branch": branch,
            "year_of_study": year, "score_type": score_type,
            "score": score if include_score else None,
            "preferred_subjects": subjects, "skills": skills, "interests": interests,
            "work_style": work_style, "career_goals": goals.strip(),
        }
        errors = validate_profile(updated)
        if errors:
            for error in errors:
                st.error(error)
        else:
            try:
                save_profile(DB_PATH, updated)
            except sqlite3.Error as exc:
                st.error(f"Could not save the profile: {exc}")
            else:
                st.session_state["profile"] = updated
                st.success("Profile saved.")
    c1, c2 = st.columns(2)
    with c1:
        if st.button("Continue to Assessment", type="primary"):
            navigate("Assessment")
    with c2:
        if st.button("Reset Form and Saved Profile"):
            st.session_state["confirm_profile_reset"] = True
    if st.session_state.get("confirm_profile_reset"):
        st.warning("This will delete the saved profile. Assessment history will remain.")
        yes, no = st.columns(2)
        with yes:
            if st.button("Confirm profile reset", key="yes_profile_reset"):
                try:
                    delete_profile(DB_PATH)
                except sqlite3.Error as exc:
                    st.error(f"Could not clear the saved profile: {exc}")
                else:
                    st.session_state["profile"] = None
                    st.session_state["confirm_profile_reset"] = False
                    st.session_state["profile_reset_notice"] = True
                    st.session_state["page"] = "Home"
                    st.session_state["pending_navigation"] = True
                    st.rerun()
        with no:
            if st.button("Cancel profile reset", key="no_profile_reset"):
                st.session_state["confirm_profile_reset"] = False
                st.rerun()
