from __future__ import annotations

import re
from typing import Any

from .calculator import NUMBER_PATTERN, extract_expression_candidate, extract_operation_and_slots


def detect_language_hint(text: str) -> str:
    lower = text.lower()
    if re.match(r"^(what is|how much is)\b", lower):
        return "en"
    return "de"


def detect_language(text: str) -> dict[str, Any]:
    lower = text.lower()
    if re.match(r"^(was ist|wieviel ist)\b", lower):
        return {"detected": "de", "confidence": 0.99}
    if re.match(r"^(what is|how much is)\b", lower):
        return {"detected": "en", "confidence": 0.99}

    german_markers = (
        "multipliziere",
        "addiere",
        "subtrahiere",
        "dividiere",
        "geteilt durch",
        "erzaehl",
        "erzähle",
        "erklaere",
        "erkläre",
        "rechne",
        "berechne",
        " mal ",
    )
    english_markers = (
        "multiply",
        "times",
        "subtract",
        "divide",
        "divided by",
        "add",
        "plus",
        "sum",
        "calculate",
    )
    if any(marker in lower for marker in german_markers):
        return {"detected": "de", "confidence": 0.95}
    if any(marker in lower for marker in english_markers):
        return {"detected": "en", "confidence": 0.95}

    if re.search(r"\d,\d", lower):
        return {"detected": "de", "confidence": 0.8}
    if re.search(r"\d\.\d", lower):
        return {"detected": "en", "confidence": 0.8}
    if re.search(
        rf"(?:\d+(?:[.,]\d*)?|[.,]\d+)(?:[eE][+-]?\d+)?\s*(?:mal|\*|plus|\+|minus|-|geteilt\s+durch|/)\s*(?:\d+(?:[.,]\d*)?|[.,]\d+)(?:[eE][+-]?\d+)?",
        lower,
    ):
        return {"detected": "de", "confidence": 0.9}
    if re.search(
        rf"(?:\d+(?:[.,]\d*)?|[.,]\d+)(?:[eE][+-]?\d+)?\s*(?:times|\*|plus|\+|minus|-|divided\s+by|/)\s*(?:\d+(?:[.,]\d*)?|[.,]\d+)(?:[eE][+-]?\d+)?",
        lower,
    ):
        return {"detected": "en", "confidence": 0.9}
    return {"detected": "unknown", "confidence": 0.0}


def detect_subject(text: str) -> dict[str, Any]:
    if extract_operation_and_slots(text) is not None:
        return {"detected": "math", "confidence": 1.0}
    if extract_expression_candidate(text) is not None:
        return {"detected": "math", "confidence": 1.0}
    return {"detected": "unknown", "confidence": 0.0}


def detect_intent(text: str, subject: str) -> dict[str, Any]:
    if subject != "math":
        return {"detected": "unknown", "confidence": 0.0}
    if extract_operation_and_slots(text) is not None:
        return {"detected": "calculate", "confidence": 1.0}
    if extract_expression_candidate(text) is not None:
        return {"detected": "calculate", "confidence": 1.0}
    return {"detected": "unknown", "confidence": 0.0}
