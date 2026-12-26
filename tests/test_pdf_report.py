from modules.pdf_report import build_report


def test_pdf_generation_returns_pdf_bytes():
    assessment = {
        "profile": {"full_name": "Student <Analyst> & Co.", "education_level": "B.E./B.Tech"},
        "answers": {"programming_interest": "High"},
        "result": {"recommendations": [], "trace": [], "conflict_resolution": "Ranked by distinct evidence."},
    }
    pdf = build_report(assessment, {})
    assert pdf.startswith(b"%PDF")
    assert len(pdf) > 500
