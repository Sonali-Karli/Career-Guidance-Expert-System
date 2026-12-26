import streamlit as st

from ui_pages.common import header


def render() -> None:
    header("About CareerGuide AI", "A student career exploration project built with transparent Traditional AI.")
    st.markdown(
        '<div class="card"><h3>Project objective</h3><p>Help students explore technology career paths '
        'using a transparent, rule-based Traditional AI expert system.</p></div>',
        unsafe_allow_html=True,
    )
    st.subheader("Traditional AI techniques")
    st.write("Knowledge representation · Rule-based expert system · IF–THEN production rules · "
             "Fact representation · Inference engine · Forward chaining · Conflict resolution · Explanation facility")
    st.subheader("System workflow")
    st.graphviz_chart("""
    digraph G {
      rankdir=LR; node [shape=box, style="rounded,filled", fillcolor="#edf4ff", color="#9bb4dd"];
      profile [label="Student Profile"]; assessment [label="Assessment Answers"];
      facts [label="Facts"]; kb [label="JSON Knowledge Base"];
      engine [label="Rule Evaluation\\nForward Chaining"];
      results [label="Recommendations\\nTransparent Scores"];
      explanation [label="Reasoning, Skills & Roadmap"];
      profile -> assessment -> facts -> engine;
      kb -> engine; engine -> results -> explanation;
    }
    """)
    st.subheader("Why Traditional AI?")
    st.write("Traditional AI encodes knowledge explicitly as facts and rules, then applies a deterministic inference process. "
             "Unlike a trained machine-learning model, this project does not learn weights from training data: each rule, "
             "condition, fired conclusion, and score contribution can be inspected.")
    st.subheader("Technology stack")
    st.write("Python · Streamlit · SQLite · JSON · Plotly · ReportLab · Pytest")
    st.info("Recommendations support exploration only; they are not predictions of success, salary, or employment.")
