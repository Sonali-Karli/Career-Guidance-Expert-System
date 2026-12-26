"""Generate a PDF report for a current or persisted assessment snapshot."""

from __future__ import annotations

from io import BytesIO
from datetime import datetime
from typing import Any
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    Paragraph,
    PageBreak,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)
from modules.skill_gap import analyze_skills


def build_report(assessment: dict[str, Any], careers: dict[str, dict[str, Any]]) -> bytes:
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=letter, rightMargin=48, leftMargin=48, topMargin=48, bottomMargin=48
    )
    styles = getSampleStyleSheet()
    story = [
        Paragraph("CareerGuide AI", styles["Title"]),
        Paragraph("Career Guidance Assessment Report", styles["Heading2"]),
        Paragraph("Generated for personal exploration; recommendations are not job guarantees.", styles["BodyText"]),
        Spacer(1, 12),
        Paragraph("Student profile", styles["Heading2"]),
    ]
    profile = assessment.get("profile", {})
    story.append(Paragraph(
        f'<b>Assessment ID:</b> {assessment.get("id", "Current assessment")} '
        f'&nbsp;&nbsp; <b>Completed:</b> {escape(str(assessment.get("created_at") or "Current session"))} '
        f'&nbsp;&nbsp; <b>Generated:</b> {datetime.now().strftime("%Y-%m-%d %H:%M")}',
        styles["BodyText"],
    ))
    for label, key in [
        ("Name", "full_name"), ("Education", "education_level"),
        ("Branch", "branch"), ("Year", "year_of_study"),
    ]:
        value = escape(str(profile.get(key) or "Not provided"))
        story.append(Paragraph(f"<b>{label}:</b> {value}", styles["BodyText"]))
    score = profile.get("score")
    if score is not None:
        story.append(Paragraph(
            f'<b>{escape(str(profile.get("score_type", "Academic score")))}:</b> {escape(str(score))}',
            styles["BodyText"],
        ))
    for label, key in [
        ("Preferred subjects", "preferred_subjects"),
        ("Interests", "interests"),
    ]:
        value = ", ".join(profile.get(key, [])) or "Not provided"
        story.append(Paragraph(f"<b>{label}:</b> {escape(value)}", styles["BodyText"]))
    if profile.get("career_goals"):
        story.append(Paragraph(
            f'<b>Career goals:</b> {escape(str(profile["career_goals"]))}', styles["BodyText"]
        ))
    answers = assessment.get("answers", {})
    story.extend([
        Paragraph(f"Completed answers: {len(answers)}", styles["BodyText"]),
        Paragraph("Skills reported by the student", styles["Heading2"]),
        Paragraph(", ".join(profile.get("skills", [])) or "No technical skills reported.", styles["BodyText"]),
        Paragraph("Career recommendations", styles["Heading2"]),
    ])
    recommendations = assessment.get("result", {}).get("recommendations", [])
    if recommendations:
        rows = [["Career", "Evidence score", "Supporting rules"]]
        for item in recommendations:
            career = careers.get(item["career_id"], {})
            rows.append([
                career.get("name", item["career_id"]),
                f'{item["score"]}% evidence coverage',
                ", ".join(item.get("rule_labels", [])) or "No named rules",
            ])
        table = Table(rows, repeatRows=1, colWidths=[130, 115, 220])
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#172c54")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cbd5e1")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("PADDING", (0, 0), (-1, -1), 7),
        ]))
        story.append(table)
        for item in recommendations:
            career = careers.get(item["career_id"], {})
            gap = analyze_skills(career, profile.get("skills", []))
            story.extend([
                PageBreak(),
                Paragraph(escape(career.get("name", item["career_id"])), styles["Heading3"]),
                Paragraph(escape(item.get("explanation", "")), styles["BodyText"]),
                Paragraph("Reported skills: " + escape(", ".join(gap["reported"]) or "None reported"), styles["BodyText"]),
                Paragraph("Unassessed skills: " + escape(", ".join(gap["unassessed"]) or "None"), styles["BodyText"]),
                Paragraph("Confirmed development gaps: " + escape(", ".join(gap["to_develop"]) or "None confirmed"), styles["BodyText"]),
                Paragraph("Learning roadmap: " + escape(" | ".join(
                    f'{phase["phase"]}: {phase["topics"]} Practice: {phase["practice"]} Project: {phase["project"]}'
                    for phase in career.get("roadmap", [])
                )), styles["BodyText"]),
                Paragraph("Projects: " + escape("; ".join(career.get("projects", []))), styles["BodyText"]),
            ])
    else:
        story.append(Paragraph(
            assessment.get("result", {}).get("insufficient_evidence_message",
                "There is not yet enough evidence for a confident ranking."),
            styles["BodyText"],
        ))
    story.extend([
        Spacer(1, 12),
        Paragraph("Scoring and reasoning", styles["Heading2"]),
        Paragraph(assessment.get("result", {}).get("conflict_resolution", ""), styles["BodyText"]),
    ])
    trace = assessment.get("result", {}).get("trace", [])
    for item in trace:
        if item["fired"]:
            conditions = "; ".join(
                f'{part["fact"]}: {part["actual"]}' for part in item["conditions"]
            )
            story.append(Paragraph(
                f'<b>{item["label"]}</b> — Fired. Evidence: {conditions}.',
                styles["BodyText"],
            ))
    doc.build(story)
    return buffer.getvalue()
