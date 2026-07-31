"""Chatbot query engine.

Responsibilities:
- Load the dataset (data/students.csv), intents (data/intents.json) and the
  trained intent classifier (models/intent_classifier.pkl).
- Map a predicted intent tag to the database column it refers to.
- Translate the user's question into slots (column, average/extreme, gender,
  specific grade) and run a safe pandas query against the dataset.
- Produce the final reply from the intent's response template.

The engine never evaluates strings from the user as code: user input is only
used as the input to a scikit-learn classifier and as regex slots, so there is
no injection surface.
"""

import json
import logging
import random
import re
from pathlib import Path

import pandas as pd

from .model import load_model

logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATASET_PATH = DATA_DIR / "students.csv"
INTENTS_PATH = DATA_DIR / "intents.json"

VALID_GRADES = {"A", "B", "C", "D", "F"}

MAX_INPUT_LENGTH = 500

# If the intent classifier is not confident enough, treat the input as
# unknown instead of guessing. Keeps out-of-scope/gibberish inputs from
# producing nonsense answers.
CONFIDENCE_THRESHOLD = 0.35

# Regex (compiled once) -> DataFrame column. The first match wins, so more
# specific patterns are listed first. Order matters.
PATTERN_TO_COLUMN = [
    (re.compile(r"final", re.IGNORECASE), "Final_Score"),
    (re.compile(r"midterm", re.IGNORECASE), "Midterm_Score"),
    (re.compile(r"total", re.IGNORECASE), "Total_Score"),
    (re.compile(r"attendance", re.IGNORECASE), "Attendance (%)"),
    (re.compile(r"assignment", re.IGNORECASE), "Assignments_Avg"),
    (re.compile(r"quiz", re.IGNORECASE), "Quizzes_Avg"),
    (re.compile(r"participation", re.IGNORECASE), "Participation_Score"),
    (re.compile(r"pass", re.IGNORECASE), "Lulus"),
    (re.compile(r"distribution", re.IGNORECASE), "Distribusi"),
    (re.compile(r"statistic", re.IGNORECASE), "Statistik"),
    (re.compile(r"age", re.IGNORECASE), "Age"),
    (re.compile(r"grade", re.IGNORECASE), "Grade"),
    (re.compile(r"count", re.IGNORECASE), "JumSis"),
]

RE_AVERAGE = re.compile(r"average|avg|\bmean\b", re.IGNORECASE)
RE_MAX = re.compile(r"highest|oldest|best|largest|max", re.IGNORECASE)
RE_MIN = re.compile(r"lowest|youngest|worst|smallest|min", re.IGNORECASE)
RE_GRADE_INLINE = re.compile(r"\bgrade\s+([A-F])\b", re.IGNORECASE)
RE_GRADE_ALONE = re.compile(r"\b([A-F])\b", re.IGNORECASE)

FALLBACK_UNKNOWN = ("I'm not sure how to answer that. I can help with questions about "
                    "total, midterm, and final scores, quizzes, assignments, participation, "
                    "attendance, grades, and basic dataset statistics. Try rephrasing, or "
                    "tap one of the example questions above.")
FALLBACK_ERROR = "Sorry, something went wrong while processing your question. Please try a simpler question."
FALLBACK_EMPTY = ("I couldn't find data that matches that question. Try a different filter, "
                  "for example: how many students got grade A?")

# Number of matching students shown before the reply collapses the rest.
MAX_STUDENTS_SHOWN = 3


def load_dataset() -> pd.DataFrame:
    return pd.read_csv(DATASET_PATH)


def load_intents() -> dict:
    with open(INTENTS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


intent_model = load_model()
df = load_dataset()
intents = load_intents()


def _column_for(tag: str):
    """Return the DataFrame column an intent tag refers to, or None."""
    for pattern, column in PATTERN_TO_COLUMN:
        if pattern.search(tag):
            return column
    return None


def extract_slots(intent_tag: str, user_input: str) -> dict:
    """Turn a predicted intent + raw input into query slots."""
    slots = {}

    column = _column_for(intent_tag)
    if column:
        slots["column"] = column

    if RE_AVERAGE.search(intent_tag):
        slots["average"] = True
    elif RE_MAX.search(intent_tag):
        slots["extreme"] = "max"
    elif RE_MIN.search(intent_tag):
        slots["extreme"] = "min"

    if "grade" in intent_tag.lower():
        match = RE_GRADE_INLINE.search(user_input)
        if match:
            grade = match.group(1).upper()
        else:
            # Fall back to the LAST standalone letter (A-F) in the input. Scanning
            # from the end avoids misreading the English article "a" as grade A
            # (e.g. "students that have a B" should extract B, not A).
            grade_matches = list(RE_GRADE_ALONE.finditer(user_input))
            if grade_matches:
                grade = grade_matches[-1].group(1).upper()
            else:
                grade = None
        if grade and grade in VALID_GRADES:
            slots["grade"] = grade

    tag_lower = intent_tag.lower()
    if "female" in tag_lower:
        slots["Gender"] = "Female"
    elif "male" in tag_lower:
        slots["Gender"] = "Male"

    return slots


def _fmt(value):
    """Format a number for display, dropping a trailing '.0' when present."""
    if isinstance(value, float) and value.is_integer():
        return int(value)
    return value


def _format_students(emails) -> str:
    """Join matching student emails into a readable reply fragment."""
    if len(emails) <= MAX_STUDENTS_SHOWN:
        return ", ".join(emails)
    shown = ", ".join(emails[:MAX_STUDENTS_SHOWN])
    return f"{shown} (+{len(emails) - MAX_STUDENTS_SHOWN} lainnya)"


def run_query(slots: dict) -> list:
    """Execute the slot-based query against the dataset.

    Always returns a list of dicts usable with str.format() via **row.
    """
    q = df.copy()

    if "column" not in slots:
        return []

    column = slots["column"]

    if column == "Lulus":
        passed = q[q["Grade"].isin(["A", "B", "C"])]
        return [{"value": _fmt(round((len(passed) / len(df)) * 100, 2))}]

    if column == "Grade":
        grade = slots.get("grade")
        if not grade:
            return []
        count = int((q["Grade"] == grade).sum())
        return [{"value": count, "grade": grade}]

    if column == "Statistik":
        stat = q.describe().round(2).to_dict()
        lines = []
        for col, values in stat.items():
            lines.append(f"\n{col}:")
            for metric, number in values.items():
                lines.append(f"  - {metric}: {number}")
        return [{"value": "\n".join(lines)}]

    if column == "Distribusi":
        counts = q["Grade"].value_counts().reindex(["A", "B", "C", "D", "F"])
        lines = [f"  {grade}: {int(count)} students" for grade, count in counts.items() if int(count) > 0]
        return [{"value": "\n".join(lines)}]

    if "Gender" in slots:
        q = q[q["Gender"] == slots["Gender"]]

    if column == "JumSis":
        return [{"value": int(len(q))}]

    if "extreme" in slots:
        if q.empty:
            return []
        value = q[column].max() if slots["extreme"] == "max" else q[column].min()
        matches = q[q[column] == value]
        emails = _format_students(matches["Email"].tolist())
        return [{"email": emails, "value": _fmt(value)}]

    if "average" in slots:
        if q.empty:
            return []
        return [{"value": _fmt(round(q[column].mean(), 2))}]

    return []


def _pick_template(intent_tag: str):
    for intent in intents["intents"]:
        if intent["tag"] == intent_tag:
            return random.choice(intent["responses"])
    return None


def respond(user_input: str) -> str:
    """Produce the chatbot reply for a raw user message."""
    text = " ".join((user_input or "").split())
    if not text:
        return FALLBACK_EMPTY
    if len(text) > MAX_INPUT_LENGTH:
        text = text[:MAX_INPUT_LENGTH]

    try:
        probabilities = intent_model.predict_proba([text])[0]
        best_index = int(probabilities.argmax())
        if probabilities[best_index] < CONFIDENCE_THRESHOLD:
            return FALLBACK_UNKNOWN
        intent_tag = intent_model.classes_[best_index]

        template = _pick_template(intent_tag)
        if template is None:
            return FALLBACK_UNKNOWN
        if "{" not in template:
            return template

        slots = extract_slots(intent_tag, text)
        results = run_query(slots)
        if not results:
            return FALLBACK_EMPTY
        return template.format(**results[0])
    except Exception:
        logger.exception("Failed to respond to user input")
        return FALLBACK_ERROR
