from __future__ import annotations

import re
from typing import Any

from .task_spec import validate_task_spec

LANGUAGE_ADAPTER_ERROR_CODES = {
    "NO_MATCH": "LANGUAGE_ADAPTER_NO_MATCH",
    "AMBIGUOUS_INPUT": "LANGUAGE_ADAPTER_AMBIGUOUS_INPUT",
    "INVALID_NUMBER": "LANGUAGE_ADAPTER_INVALID_NUMBER",
    "TASK_SPEC_INVALID": "LANGUAGE_ADAPTER_TASK_SPEC_INVALID",
    "UNSUPPORTED_LANGUAGE": "LANGUAGE_ADAPTER_UNSUPPORTED_LANGUAGE",
}

DEFAULT_MAX_STEPS = 10
SUPPORTED_LANGUAGE = "de"

_GOAL_SEARCH_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "DE.MATH.GOAL_SEARCH.001",
        re.compile(r"^rechne(?: mir)? so lange bis ich (?P<target>-?\d+) bei (?P<start>-?\d+) habe$"),
    ),
    (
        "DE.MATH.GOAL_SEARCH.002",
        re.compile(r"^rechne von (?P<start>-?\d+) bis (?P<target>-?\d+)$"),
    ),
    (
        "DE.MATH.GOAL_SEARCH.003",
        re.compile(r"^finde einen rechenweg von (?P<start>-?\d+) zu (?P<target>-?\d+)$"),
    ),
    (
        "DE.MATH.GOAL_SEARCH.004",
        re.compile(r"^wie komme ich rechnerisch von (?P<start>-?\d+) auf (?P<target>-?\d+)$"),
    ),
    (
        "DE.MATH.GOAL_SEARCH.005",
        re.compile(r"^starte bei (?P<start>-?\d+) und erreiche (?P<target>-?\d+)$"),
    ),
    (
        "DE.MATH.GOAL_SEARCH.006",
        re.compile(r"^von (?P<start>-?\d+) auf (?P<target>-?\d+) rechnen$"),
    ),
)


class LanguageAdapter:
    def parse_to_task_spec(self, user_input: str) -> dict[str, Any]:
        normalized = _normalize_input(user_input)
        if not normalized:
            return _no_match_result(
                message="No deterministic language pattern matched.",
                language=SUPPORTED_LANGUAGE,
            )
        if _looks_english(normalized):
            return _error_result(
                code=LANGUAGE_ADAPTER_ERROR_CODES["UNSUPPORTED_LANGUAGE"],
                message="Input language is not supported by this adapter.",
                language="en",
            )
        if _is_ambiguous_goal_search(normalized):
            return _error_result(
                code=LANGUAGE_ADAPTER_ERROR_CODES["AMBIGUOUS_INPUT"],
                message="Input is ambiguous and cannot be mapped deterministically.",
                language=SUPPORTED_LANGUAGE,
            )

        for pattern_id, pattern in _GOAL_SEARCH_PATTERNS:
            match = pattern.fullmatch(normalized)
            if not match:
                continue
            try:
                start = int(match.group("start"))
                target = int(match.group("target"))
            except Exception:
                return _error_result(
                    code=LANGUAGE_ADAPTER_ERROR_CODES["INVALID_NUMBER"],
                    message="Could not parse numeric slots from matched input.",
                    language=SUPPORTED_LANGUAGE,
                    pattern_id=pattern_id,
                )

            candidate = {
                "subject": "math",
                "intent": "goal_search",
                "start": start,
                "target": target,
                "max_steps": DEFAULT_MAX_STEPS,
            }
            validation = validate_task_spec(candidate)
            if validation.get("status") != "ok":
                return {
                    "status": "error",
                    "language": SUPPORTED_LANGUAGE,
                    "pattern_id": pattern_id,
                    "task_spec_candidate": candidate,
                    "task_spec_validation": validation,
                    "errors": [
                        {
                            "code": LANGUAGE_ADAPTER_ERROR_CODES["TASK_SPEC_INVALID"],
                            "message": "Matched language pattern produced an invalid TaskSpec.",
                        }
                    ],
                }

            return {
                "status": "matched",
                "language": SUPPORTED_LANGUAGE,
                "pattern_id": pattern_id,
                "task_spec_candidate": candidate,
                "task_spec_validation": validation,
                "errors": [],
            }

        return _no_match_result(
            message="No deterministic language pattern matched.",
            language=SUPPORTED_LANGUAGE,
        )


def parse_to_task_spec(user_input: str) -> dict[str, Any]:
    return LanguageAdapter().parse_to_task_spec(user_input)


def build_language_adapter_trace(adapter_result: dict[str, Any]) -> dict[str, Any]:
    return {
        "language_adapter": {
            "status": adapter_result.get("status"),
            "language": adapter_result.get("language"),
            "pattern_id": adapter_result.get("pattern_id"),
        },
        "task_spec": adapter_result.get("task_spec_candidate"),
        "task_spec_validation": adapter_result.get("task_spec_validation"),
    }


def _normalize_input(text: str) -> str:
    normalized = text.strip().lower()
    normalized = re.sub(r"[?.!]+$", "", normalized).strip()
    normalized = re.sub(r"\s+", " ", normalized)
    return normalized


def _looks_english(text: str) -> bool:
    return text.startswith("calculate ") or text.startswith("find ") or " from " in text


def _is_ambiguous_goal_search(text: str) -> bool:
    return re.search(r"\b(?:von|bei)\s+-?\d+\s+(?:bis|auf|zu)\s+-?\d+\s+und\s+-?\d+\b", text) is not None


def _no_match_result(message: str, language: str) -> dict[str, Any]:
    return {
        "status": "no_match",
        "language": language,
        "pattern_id": None,
        "task_spec_candidate": None,
        "task_spec_validation": None,
        "errors": [{"code": LANGUAGE_ADAPTER_ERROR_CODES["NO_MATCH"], "message": message}],
    }


def _error_result(code: str, message: str, language: str, pattern_id: str | None = None) -> dict[str, Any]:
    return {
        "status": "error",
        "language": language,
        "pattern_id": pattern_id,
        "task_spec_candidate": None,
        "task_spec_validation": None,
        "errors": [{"code": code, "message": message}],
    }
