import streamlit as st
import sqlite3

from config import DB_PATH
from modules.database import save_assessment
from modules.inference_engine import run_inference
from ui_pages.common import get_questions, get_rules, header, navigate

SCALE = ["Very Low", "Low", "Medium", "High", "Very High"]


def _save_section(questions: list[dict]) -> None:
    for question in questions:
        key = f'answer_{question["id"]}'
        answer = st.session_state.get(key)
        if answer is None:
            st.session_state["answers"].pop(question["id"], None)
        else:
            st.session_state["answers"][question["id"]] = answer


def render() -> None:
    questions = get_questions()
    sections: dict[str, list[dict]] = {}
    for question in questions:
        sections.setdefault(question["section"], []).append(question)
    section_names = list(sections)
    st.session_state.setdefault("answers", {})
    st.session_state.setdefault("assessment_section", 0)
    header("Career Assessment", "Answer honestly. There are no right or wrong answers.")
    if not st.session_state.get("profile"):
        st.info("You can take the assessment without a profile; add one later to personalize saved reports.")
    if st.session_state.get("assessment_stage") == "review":
        st.subheader("Review your answers")
        unanswered = [q for q in questions if q["id"] not in st.session_state["answers"]]
        for section, group in sections.items():
            with st.expander(f"{section} ({sum(q['id'] in st.session_state['answers'] for q in group)}/{len(group)} answered)"):
                for q in group:
                    st.write(f"**{q['text']}** — {st.session_state['answers'].get(q['id'], 'Not answered')}")
        if unanswered:
            st.error(f"Answer all required questions before submission ({len(unanswered)} unanswered).")
        left, right = st.columns(2)
        with left:
            if st.button("← Back to Questions"):
                st.session_state["assessment_stage"] = "questions"
                st.session_state["assessment_section"] = len(section_names) - 1
                st.rerun()
        with right:
            if st.button("Submit Assessment", type="primary", disabled=bool(unanswered)):
                answers = dict(st.session_state["answers"])
                result = run_inference(answers, get_rules())
                if not result["sufficient_evidence"]:
                    result["insufficient_evidence_message"] = (
                        "Your answers did not satisfy enough combined production rules for a confident ranking. "
                        "The system requires at least 35% distinct-fact evidence coverage. Review your interests "
                        "or explore all careers without interpreting this as a negative result."
                    )
                try:
                    assessment_id = save_assessment(
                        DB_PATH, st.session_state.get("profile") or {}, answers, result
                    )
                except sqlite3.Error as exc:
                    st.error(f"Could not save the assessment: {exc}")
                    return
                st.session_state["result"] = result
                st.session_state["assessment_id"] = assessment_id
                st.session_state["assessment_snapshot"] = {
                    "id": assessment_id, "profile": st.session_state.get("profile") or {},
                    "answers": answers, "result": result,
                }
                st.session_state["assessment_stage"] = "questions"
                st.session_state["assessment_section"] = 0
                st.session_state["answers"] = {}
                navigate("Results")
        return

    index = st.session_state["assessment_section"]
    section = section_names[index]
    group = sections[section]
    answered = sum(q["id"] in st.session_state["answers"] for q in questions)
    question_start = sum(len(sections[name]) for name in section_names[:index]) + 1
    st.progress(answered / len(questions),
                text=f"Questions {question_start}–{question_start + len(group) - 1} of {len(questions)} · {section}")
    st.caption(f"Section {index + 1} of {len(section_names)}")
    for q in group:
        key = f'answer_{q["id"]}'
        if q["id"] in st.session_state["answers"]:
            st.session_state.setdefault(key, st.session_state["answers"][q["id"]])
        st.markdown(f"**{q['text']}**")
        options = SCALE if q["type"] == "scale" else q["options"]
        prior = st.session_state["answers"].get(q["id"])
        selected_index = options.index(prior) if prior in options else None
        if q["type"] == "scale":
            st.radio("Choose one", options, index=selected_index, key=key, horizontal=True,
                     label_visibility="collapsed")
        else:
            st.radio("Choose one", options, index=selected_index, key=key, label_visibility="collapsed")
    _save_section(group)
    previous, next_button = st.columns(2)
    with previous:
        if st.button("← Previous", disabled=index == 0):
            _save_section(group)
            st.session_state["assessment_section"] = max(0, index - 1)
            st.rerun()
    with next_button:
        if index < len(section_names) - 1:
            if st.button("Next →", type="primary"):
                missing = [q for q in group if q["id"] not in st.session_state["answers"]]
                if missing:
                    st.error("Please answer every question in this section.")
                else:
                    st.session_state["assessment_section"] = index + 1
                    st.rerun()
        elif st.button("Review Answers →", type="primary"):
            if len(st.session_state["answers"]) != len(questions):
                st.error("Please answer every question before reviewing.")
            else:
                st.session_state["assessment_stage"] = "review"
                st.rerun()
    if st.button("Back to Profile"):
        navigate("Student Profile")
    if st.button("Restart Assessment"):
        st.session_state["confirm_restart"] = True
    if st.session_state.get("confirm_restart"):
        st.warning("Restarting clears the in-progress answers. Completed history is retained.")
        yes, no = st.columns(2)
        with yes:
            if st.button("Confirm restart"):
                st.session_state["answers"] = {}
                st.session_state["assessment_section"] = 0
                st.session_state["assessment_stage"] = "questions"
                st.session_state["confirm_restart"] = False
                st.rerun()
        with no:
            if st.button("Cancel restart"):
                st.session_state["confirm_restart"] = False
                st.rerun()
