"""Loads the domain and question data from the JSON files in data/."""
import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_domains():
    with open(DATA_DIR / "domains.json", encoding="utf-8") as f:
        return json.load(f)


def load_questions():
    with open(DATA_DIR / "questions.json", encoding="utf-8") as f:
        return json.load(f)
