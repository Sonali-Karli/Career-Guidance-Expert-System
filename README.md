# Career Guidance Expert System Using Traditional AI

**CareerGuide AI** is a locally run student career exploration app. Recommendations come from explicit JSON IF–THEN rules, fact evaluation, forward chaining, and transparent evidence-coverage scoring. It does not use a trained machine-learning model or external AI API.

## Requirements

- Python 3.11 or later
- Streamlit 1.50 or later (installed from `requirements.txt`)
- Windows PowerShell

## Setup and run

From this project folder in PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL printed by Streamlit. The SQLite database (`career_guide.db`) is created automatically in this folder. Profiles and completed assessment snapshots remain on this device.

If PowerShell blocks activation, run the commands using the environment executable directly:

```powershell
py -3.11 -m pip install -r requirements.txt
py -3.11 -m streamlit run app.py
```

## Tests

```powershell
python -m pytest -q
```

## Structure

- `app.py`, `ui_pages/` — Streamlit UI and navigation (kept outside Streamlit's reserved `pages/` auto-discovery folder)
- `data/` — career knowledge base, assessment questions, and production rules
- `modules/inference_engine.py`, `modules/scoring.py` — independent Traditional AI and scoring
- `modules/database.py` — SQLite persistence
- `modules/pdf_report.py` — ReportLab export
- `tests/` — inference, scoring, persistence, and PDF tests

Scores indicate the share of assessed, distinct career-related facts used in rules that supported at least one fired rule. A fact reused by multiple rules is counted once, and missing facts are excluded rather than treated as negative. Scores are not probabilities of career success. Skills not reported by a student are treated as unassessed, not as absent.

A career is included in the ranked recommendations at 35% distinct-fact coverage or higher. Rankings sort by coverage and break ties by career ID alphabetically.
