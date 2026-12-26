import streamlit as st

from modules.skill_gap import analyze_skills
from ui_pages.common import get_careers, header, navigate


def selected_career():
    careers = get_careers()
    career_id = st.session_state.get("selected_career")
    if career_id not in careers:
        career_id = next(iter(careers))
    selected = st.selectbox(
        "Select a career",
        list(careers),
        index=list(careers).index(career_id),
        format_func=lambda item: careers[item]["name"],
        key="career_selector",
    )
    st.session_state["selected_career"] = selected
    return careers[selected]


def _match(career_id: str):
    for item in st.session_state.get("result", {}).get("all_scores", []):
        if item["career_id"] == career_id:
            return item
    return None


def render_details() -> None:
    career = selected_career()
    header(f'{career["icon"]} {career["name"]}', career["overview"])
    match = _match(career["id"])
    if match:
        st.progress(match["score"] / 100, text=f'{match["score"]}% rule evidence coverage')
    tabs = st.tabs(["Overview", "Skills & Tools", "Learning Roadmap", "Job Roles"])
    with tabs[0]:
        st.write(career["overview"])
        st.markdown("**Relevant interests**")
        st.write(", ".join(career["interests"]))
        st.markdown("**Project ideas**")
        for project in career["projects"]:
            st.markdown(f"- {project}")
    with tabs[1]:
        profile = st.session_state.get("profile") or {}
        gap = analyze_skills(career, profile.get("skills", []))
        a, b = st.columns(2)
        with a:
            st.markdown("#### Reported skills")
            st.write(", ".join(gap["reported"]) or "No matching skills have been reported yet.")
        with b:
            st.markdown("#### Skills not yet reported")
            st.write(", ".join(gap["unassessed"]) or "No additional skills listed.")
        st.markdown("#### Skills requiring further development")
        st.write(", ".join(gap["to_develop"]) or "No development gaps have been confirmed.")
        st.caption("Unreported does not mean absent; unreported skills remain unassessed.")
        st.markdown("#### Required technical skills")
        st.write(", ".join(career["technical_skills"]))
        st.markdown("#### Relevant soft skills")
        st.write(", ".join(career["soft_skills"]))
        st.markdown("#### Tools and technologies")
        st.write(", ".join(career["tools"]))
        st.markdown("#### Suggested beginner learning activities")
        for activity in gap["beginner_activities"]:
            st.markdown(f"- {activity}")
    with tabs[2]:
        for phase in career["roadmap"]:
            with st.expander(phase["phase"], expanded=False):
                st.markdown(f'**Topics:** {phase["topics"]}')
                st.markdown(f'**Practice:** {phase["practice"]}')
                st.markdown(f'**Example project:** {phase["project"]}')
    with tabs[3]:
        for role in career["jobs"]:
            st.markdown(f'**{role["title"]}** — {role["description"]}')
        st.caption("These are examples of entry-level roles, not employment promises.")
    c1, c2 = st.columns(2)
    with c1:
        if st.button("← Back to Results"):
            navigate("Results")
    with c2:
        if st.button("Compare this career"):
            st.session_state["compare_careers"] = [career["id"]]
            st.session_state["compare_selection"] = [career["id"]]
            navigate("Career Comparison")


def render_roadmap() -> None:
    career = selected_career()
    header("Learning Roadmap", f'Career-specific steps for {career["name"]}. Move at a pace that suits your learning needs.')
    for phase in career["roadmap"]:
        with st.expander(phase["phase"], expanded=True):
            st.markdown(f'**Topics to learn:** {phase["topics"]}')
            st.markdown(f'**Practice activities:** {phase["practice"]}')
            st.markdown(f'**Example project:** {phase["project"]}')
    st.subheader("Project ideas")
    for project in career["projects"]:
        st.markdown(f"- {project}")
    if st.button("Open Career Details"):
        navigate("Career Details")


def render_comparison() -> None:
    careers = get_careers()
    keys = list(careers)
    names = {key: careers[key]["name"] for key in keys}
    prior = [item for item in st.session_state.get("compare_careers", []) if item in keys]
    st.session_state.setdefault("compare_selection", prior or keys[:2])
    header("Compare Careers", "Compare two or three career paths side by side.")
    selected = st.multiselect("Choose 2 or 3 careers", keys,
        format_func=lambda item: names[item], max_selections=3, key="compare_selection")
    if len(selected) < 2:
        st.info("Select at least two careers to compare.")
        return
    dimensions = [
        ("Overview", "overview"),
        ("Relevant interests", "interests"),
        ("Technical skills", "technical_skills"),
        ("Soft skills", "soft_skills"),
        ("Reported skills", None),
        ("Unassessed skills", None),
        ("Confirmed development gaps", None),
        ("Suggested tools", "tools"),
        ("Example projects", "projects"),
        ("Learning roadmap", "roadmap"),
    ]
    profile = st.session_state.get("profile") or {}
    rows = []
    for label, key in dimensions:
        values = [label]
        for career_id in selected:
            career = careers[career_id]
            if key:
                value = career[key]
                if key == "roadmap":
                    value = [f'{phase["phase"]}: {phase["topics"]}' for phase in value]
            else:
                gap = analyze_skills(career, profile.get("skills", []))
                gap_key = {
                    "Reported skills": "reported",
                    "Unassessed skills": "unassessed",
                    "Confirmed development gaps": "to_develop",
                }[label]
                value = gap[gap_key]
            values.append("\n".join(value) if isinstance(value, list) else value)
        rows.append(values)
    st.dataframe(
        { "Category": [row[0] for row in rows],
          **{names[career_id]: [row[index + 1] for row in rows]
             for index, career_id in enumerate(selected)} },
        hide_index=True, width="stretch",
    )
    if st.button("Back to Results"):
        navigate("Results")
