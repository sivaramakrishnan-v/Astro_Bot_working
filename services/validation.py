from __future__ import annotations

from datetime import datetime


def validate_date(text: str):
    try:
        dt = datetime.strptime(text, "%Y-%m-%d")
        if not (1900 <= dt.year <= 2100):
            return False, "Year must be between 1900 and 2100."
        return True, None
    except ValueError:
        return False, None


def validate_time(text: str):
    try:
        datetime.strptime(text, "%H:%M")
        return True, None
    except ValueError:
        return False, None


def validate_place(text: str):
    if not text or len(text.strip()) < 2:
        return False, "Place cannot be empty."
    if len(text) > 120:
        return False, "Place seems too long; please keep it under 120 characters."
    return True, None


def build_summary(dob: str | None, t: str | None, place: str | None) -> str:
    return (
        "Thanks! Here is what I captured:\n"
        f"- Date of Birth: {dob}\n"
        f"- Time of Birth: {t}\n"
        f"- Place of Birth: {place}"
    )


def validate_float_in_range(text: str, low: float, high: float, label: str):
    try:
        val = float(text)
    except Exception:
        return False, f"{label} must be a number."
    if not (low <= val <= high):
        return False, f"{label} must be between {low} and {high}."
    return True, val

