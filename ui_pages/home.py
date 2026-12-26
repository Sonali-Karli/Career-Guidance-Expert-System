import streamlit as st

from config import ROOT_DIR
from ui_pages.common import get_careers, header, navigate


def render() -> None:
    careers = get_careers()
    if st.session_state.pop("profile_reset_notice", False):
        st.success("Saved profile cleared. Completed assessment history was retained.")
    hero_text, hero_image = st.columns([3, 2], vertical_alignment="center")
    with hero_text:
        st.markdown(
            '<div class="hero"><div class="eyebrow">Traditional AI · Transparent guidance</div>'
            '<h1>Find Your Ideal Career with the Power of AI</h1>'
            '<p>Our transparent expert system evaluates your assessment answers against '
            'explicit career rules and explains every match.</p></div>',
            unsafe_allow_html=True,
        )
    with hero_image:
        st.image(str(ROOT_DIR / "assets" / "career_illustration.svg"), width="stretch")
    _, action1, action2 = st.columns([1, 1, 1])
    with action1:
        if st.button("Start Assessment →", type="primary"):
            navigate("Assessment")
    with action2:
        if st.button("Complete Your Profile"):
            navigate("Student Profile")
    header("Popular Career Paths", "Explore six technology careers in the knowledge base.")
    for start in range(0, len(careers), 3):
        cols = st.columns(3)
        for col, career in zip(cols, list(careers.values())[start:start + 3]):
            with col:
                st.markdown(
                    f'<div class="card"><h3>{career["icon"]} &nbsp;{career["name"]}</h3>'
                    f'<p>{career["overview"]}</p></div>', unsafe_allow_html=True
                )
                if st.button(f'Explore {career["name"]}', key=f'home_{career["id"]}'):
                    st.session_state["selected_career"] = career["id"]
                    st.session_state["career_selector"] = career["id"]
                    navigate("Career Details")
    header("How It Works")
    st.markdown(
        '<div class="card"><b>Profile → Assessment → Facts → Knowledge Base → '
        'Inference Engine → Recommendations → Explanation and Roadmap</b><p>'
        'CareerGuide AI uses explicit IF–THEN rules and forward chaining. Your answers '
        'are evaluated as evidence; no trained model or external AI service is used.</p></div>',
        unsafe_allow_html=True,
    )
    st.info("Recommendations are for exploration and do not predict career success or guarantee employment.")
