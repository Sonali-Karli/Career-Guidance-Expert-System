from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import streamlit as st

from config import CAREERS_PATH, QUESTIONS_PATH, RULES_PATH


def load_json(path: Path) -> Any:
    with path.open(encoding="utf-8") as file:
        return json.load(file)


def get_careers() -> dict[str, dict[str, Any]]:
    return {item["id"]: item for item in load_json(CAREERS_PATH)}


def get_questions() -> list[dict[str, Any]]:
    return load_json(QUESTIONS_PATH)


def get_rules() -> list[dict[str, Any]]:
    return load_json(RULES_PATH)


def navigate(page: str) -> None:
    st.session_state["page"] = page
    st.session_state["pending_navigation"] = True
    st.rerun()


def header(title: str, subtitle: str | None = None) -> None:
    st.title(title)
    if subtitle:
        st.markdown(f'<p class="subtle">{subtitle}</p>', unsafe_allow_html=True)


def show_career_card(career: dict[str, Any], item: dict[str, Any] | None = None) -> None:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    left, right = st.columns([4, 1])
    with left:
        st.markdown(f"### {career['icon']} &nbsp; {career['name']}")
        st.write(career["overview"])
    with right:
        if item:
            st.markdown(f'<div class="score">{item["score"]}%</div><small>evidence coverage</small>',
                        unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)
