from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
DATA_DIR = ROOT_DIR / "data"
DB_PATH = ROOT_DIR / "career_guide.db"
APP_NAME = "CareerGuide AI"
CAREERS_PATH = DATA_DIR / "careers.json"
RULES_PATH = DATA_DIR / "rules.json"
QUESTIONS_PATH = DATA_DIR / "questions.json"

