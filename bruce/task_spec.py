from __future__ import annotations

from dataclasses import dataclass
from typing import Any

TASK_SPEC_ERROR_CODES = {
    "NOT_OBJECT": "TASK_SPEC_NOT_OBJECT",
    "MISSING_FIELD": "TASK_SPEC_MISSING_FIELD",
    "UNKNOWN_SUBJECT": "TASK_SPEC_UNKNOWN_SUBJECT",
    "UNKNOWN_INTENT": "TASK_SPEC_UNKNOWN_INTENT",
    "UNSUPPORTED_COMBINATION": "TASK_SPEC_UNSUPPORTED_COMBINATION",
    "INVALID_NUMBER": "TASK_SPEC_INVALID_NUMBER",
    "INVALID_LIMIT": "TASK_SPEC_INVALID_LIMIT",
    "INVALID_OPERATION": "TASK_SPEC_INVALID_OPERATION",
    "INVALID_CONSTRAINT": "TASK_SPEC_INVALID_CONSTRAINT",
}

ALLOWED_SUBJECTS = {"math"}
KNOWN_INTENTS = {"goal_search"}
SUPPORTED_COMBINATIONS = {("math", "goal_search")}

ALLOWED_GOAL_SEARCH_OPERATIONS = ("add", "subtract", "multiply", "divide")
DEFAULT_ALLOWED_OPERATIONS = list(ALLOWED_GOAL_SEARCH_OPERATIONS)
DEFAULT_CONSTRAINTS = {
    "integer_only": True,
    "allow_negative": False,
}
MAX_STEPS_MIN = 1
MAX_STEPS_MAX = 20


@dataclass
class TaskSpecValidationResult:
    status: str
    normalized_task_spec: dict[str, Any] | None
    errors: list[dict[str, Any]]

    def to_dict(self) -> dict[str, Any]:
        return {
            "status": self.status,
            "normalized_task_spec": self.normalized_task_spec,
            "errors": self.errors,
        }


class TaskSpecValidator:
    def validate(self, task_spec: Any) -> TaskSpecValidationResult:
        errors: list[dict[str, Any]] = []
        if not isinstance(task_spec, dict):
            errors.append(
                _error(
                    code=TASK_SPEC_ERROR_CODES["NOT_OBJECT"],
                    field="task_spec",
                    message="TaskSpec must be an object.",
                )
            )
            return TaskSpecValidationResult(status="error", normalized_task_spec=None, errors=errors)

        subject = task_spec.get("subject")
        intent = task_spec.get("intent")
        if subject is None:
            errors.append(_error(TASK_SPEC_ERROR_CODES["MISSING_FIELD"], "subject", "Required field is missing: subject"))
        if intent is None:
            errors.append(_error(TASK_SPEC_ERROR_CODES["MISSING_FIELD"], "intent", "Required field is missing: intent"))
        if errors:
            return TaskSpecValidationResult(status="error", normalized_task_spec=None, errors=errors)

        if not isinstance(subject, str) or subject not in ALLOWED_SUBJECTS:
            errors.append(_error(TASK_SPEC_ERROR_CODES["UNKNOWN_SUBJECT"], "subject", f"Unknown subject: {subject!r}"))
            return TaskSpecValidationResult(status="error", normalized_task_spec=None, errors=errors)
        if not isinstance(intent, str) or intent not in KNOWN_INTENTS:
            errors.append(_error(TASK_SPEC_ERROR_CODES["UNKNOWN_INTENT"], "intent", f"Unknown intent: {intent!r}"))
            return TaskSpecValidationResult(status="error", normalized_task_spec=None, errors=errors)
        if (subject, intent) not in SUPPORTED_COMBINATIONS:
            errors.append(
                _error(
                    TASK_SPEC_ERROR_CODES["UNSUPPORTED_COMBINATION"],
                    "intent",
                    f"Unsupported subject/intent combination: {subject}.{intent}",
                )
            )
            return TaskSpecValidationResult(status="error", normalized_task_spec=None, errors=errors)

        return self._validate_math_goal_search(task_spec=task_spec, errors=errors)

    def _validate_math_goal_search(self, task_spec: dict[str, Any], errors: list[dict[str, Any]]) -> TaskSpecValidationResult:
        for field in ("start", "target", "max_steps"):
            if field not in task_spec:
                errors.append(
                    _error(
                        code=TASK_SPEC_ERROR_CODES["MISSING_FIELD"],
                        field=field,
                        message=f"Required field is missing: {field}",
                    )
                )
        if errors:
            return TaskSpecValidationResult(status="error", normalized_task_spec=None, errors=errors)

        start = _parse_number_field("start", task_spec.get("start"), errors)
        target = _parse_number_field("target", task_spec.get("target"), errors)
        max_steps = _parse_max_steps(task_spec.get("max_steps"), errors)
        operations = _parse_operations(task_spec.get("allowed_operations"), errors)
        constraints = _parse_constraints(task_spec.get("constraints"), errors)
        metadata = task_spec.get("metadata")
        if metadata is not None and not isinstance(metadata, dict):
            errors.append(
                _error(
                    code=TASK_SPEC_ERROR_CODES["INVALID_CONSTRAINT"],
                    field="metadata",
                    message="metadata must be an object when provided.",
                )
            )
        if (
            constraints
            and constraints.get("allow_negative") is False
            and ((start is not None and start < 0) or (target is not None and target < 0))
        ):
            if start is not None and start < 0:
                errors.append(
                    _error(
                        code=TASK_SPEC_ERROR_CODES["INVALID_CONSTRAINT"],
                        field="start",
                        message="start must be >= 0 when constraints.allow_negative is false.",
                    )
                )
            if target is not None and target < 0:
                errors.append(
                    _error(
                        code=TASK_SPEC_ERROR_CODES["INVALID_CONSTRAINT"],
                        field="target",
                        message="target must be >= 0 when constraints.allow_negative is false.",
                    )
                )
        if errors:
            return TaskSpecValidationResult(status="error", normalized_task_spec=None, errors=errors)

        normalized: dict[str, Any] = {
            "subject": "math",
            "intent": "goal_search",
            "start": start,
            "target": target,
            "allowed_operations": operations,
            "max_steps": max_steps,
            "constraints": constraints,
        }
        if metadata is not None:
            normalized["metadata"] = metadata
        return TaskSpecValidationResult(status="ok", normalized_task_spec=normalized, errors=[])


def validate_task_spec(task_spec: Any) -> dict[str, Any]:
    return TaskSpecValidator().validate(task_spec).to_dict()


def build_task_spec_validation_trace(validation_result: dict[str, Any]) -> dict[str, Any]:
    status = validation_result.get("status", "error")
    errors = validation_result.get("errors", [])
    return {"task_spec_validation": {"status": status, "errors": errors}}


def _error(code: str, field: str, message: str) -> dict[str, Any]:
    return {"code": code, "field": field, "message": message}


def _parse_number_field(field: str, value: Any, errors: list[dict[str, Any]]) -> int | float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        errors.append(_error(TASK_SPEC_ERROR_CODES["INVALID_NUMBER"], field, f"Field must be numeric: {field}"))
        return None
    if isinstance(value, float) and value.is_integer():
        return int(value)
    return value


def _parse_max_steps(value: Any, errors: list[dict[str, Any]]) -> int | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        errors.append(
            _error(
                TASK_SPEC_ERROR_CODES["INVALID_LIMIT"],
                "max_steps",
                "max_steps must be a numeric value.",
            )
        )
        return None
    max_steps = int(value)
    if max_steps != value:
        errors.append(
            _error(
                TASK_SPEC_ERROR_CODES["INVALID_LIMIT"],
                "max_steps",
                "max_steps must be an integer.",
            )
        )
        return None
    if max_steps < MAX_STEPS_MIN or max_steps > MAX_STEPS_MAX:
        errors.append(
            _error(
                TASK_SPEC_ERROR_CODES["INVALID_LIMIT"],
                "max_steps",
                f"max_steps must be between {MAX_STEPS_MIN} and {MAX_STEPS_MAX}.",
            )
        )
        return None
    return max_steps


def _parse_operations(value: Any, errors: list[dict[str, Any]]) -> list[str]:
    if value is None:
        return list(DEFAULT_ALLOWED_OPERATIONS)
    if not isinstance(value, list) or not value:
        errors.append(
            _error(
                TASK_SPEC_ERROR_CODES["INVALID_OPERATION"],
                "allowed_operations",
                "allowed_operations must be a non-empty list.",
            )
        )
        return []

    normalized: list[str] = []
    seen: set[str] = set()
    for item in value:
        if not isinstance(item, str):
            errors.append(
                _error(
                    TASK_SPEC_ERROR_CODES["INVALID_OPERATION"],
                    "allowed_operations",
                    "allowed_operations entries must be strings.",
                )
            )
            continue
        op = item.strip().lower()
        if op not in ALLOWED_GOAL_SEARCH_OPERATIONS:
            errors.append(
                _error(
                    TASK_SPEC_ERROR_CODES["INVALID_OPERATION"],
                    "allowed_operations",
                    f"Operation is not allowed: {item}",
                )
            )
            continue
        if op not in seen:
            normalized.append(op)
            seen.add(op)
    return normalized


def _parse_constraints(value: Any, errors: list[dict[str, Any]]) -> dict[str, bool]:
    if value is None:
        return dict(DEFAULT_CONSTRAINTS)
    if not isinstance(value, dict):
        errors.append(
            _error(
                TASK_SPEC_ERROR_CODES["INVALID_CONSTRAINT"],
                "constraints",
                "constraints must be an object.",
            )
        )
        return {}

    integer_only = value.get("integer_only", DEFAULT_CONSTRAINTS["integer_only"])
    allow_negative = value.get("allow_negative", DEFAULT_CONSTRAINTS["allow_negative"])
    if not isinstance(integer_only, bool):
        errors.append(
            _error(
                TASK_SPEC_ERROR_CODES["INVALID_CONSTRAINT"],
                "constraints.integer_only",
                "constraints.integer_only must be a boolean.",
            )
        )
    if not isinstance(allow_negative, bool):
        errors.append(
            _error(
                TASK_SPEC_ERROR_CODES["INVALID_CONSTRAINT"],
                "constraints.allow_negative",
                "constraints.allow_negative must be a boolean.",
            )
        )
    if errors:
        return {}
    return {"integer_only": integer_only, "allow_negative": allow_negative}
