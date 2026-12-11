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


def load_insights():
    """Career outlook data (pay, growth, AI overlap, skills) with a source for every figure."""
    with open(DATA_DIR / "career_insights.json", encoding="utf-8") as f:
        return json.load(f)


def load_resources():
    """Hand-picked free courses and YouTube channels for each domain."""
    with open(DATA_DIR / "learning_resources.json", encoding="utf-8") as f:
        return json.load(f)
