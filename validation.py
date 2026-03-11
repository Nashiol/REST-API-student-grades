"""
validation.py — Input validation helpers for grade requests.
"""
from typing import Any


def score_to_letter(score: float) -> str:
    """Convert a numeric score (0-100) to a letter grade."""
    if score >= 90:
        return "A"
    if score >= 80:
        return "B"
    if score >= 70:
        return "C"
    if score >= 60:
        return "D"
    return "F"


def validate_grade_input(data: Any) -> dict:
    """
    Validate the POST body for creating a grade.

    Returns a dict with:
      - 'errors': dict of field -> message (empty if valid)
      - 'cleaned': dict of validated & cleaned values (only present when errors is empty)
    """
    errors: dict[str, str] = {}

    if not isinstance(data, dict):
        return {"errors": {"body": "Request body must be a JSON object."}}

    # --- subject ---
    subject = data.get("subject")
    if subject is None:
        errors["subject"] = "Field 'subject' is required."
    elif not isinstance(subject, str) or not subject.strip():
        errors["subject"] = "Field 'subject' must be a non-empty string."
    else:
        subject = subject.strip()

    # --- score ---
    score = data.get("score")
    if score is None:
        errors["score"] = "Field 'score' is required."
    elif not isinstance(score, (int, float)) or isinstance(score, bool):
        errors["score"] = "Field 'score' must be a number."
    elif not (0 <= float(score) <= 100):
        errors["score"] = "Field 'score' must be between 0 and 100."
    else:
        score = float(score)

    if errors:
        return {"errors": errors}

    return {
        "errors": {},
        "cleaned": {
            "subject": subject,
            "score": score,
            "grade_letter": score_to_letter(score),
        },
    }
