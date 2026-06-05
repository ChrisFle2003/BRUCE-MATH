from __future__ import annotations

import re
from typing import Any

DECIMAL_STYLES = {"auto", "dot", "comma"}
SEQUENCE_FIELDS = {"sequence", "next_values", "max_patterns"}
RANGE_FIELDS = {"start", "stop", "step"}
OPTIMIZE_EXPRESSION_FIELDS = {"expression"}
RATIONAL_EXPRESSION_FIELDS = {"expression", "persist_trace"}
LINEAR_EQUATION_PREVIEW_FIELDS = {"expression", "persist_trace"}
LINEAR_EQUATION_SOLVER_FIELDS = {"expression", "persist_trace"}
QUADRATIC_EQUATION_PREVIEW_FIELDS = {"expression", "persist_trace"}
QUADRATIC_EQUATION_SOLVER_FIELDS = {"expression", "persist_trace"}
STRUCTURED_FIELDS = {
    "original_user_query",
    "task_type",
    "normalized_expression",
    "operation_hint",
    "language",
    "requested_output",
    "decimal_style",
    "persist_trace",
}
RAW_FIELDS = {"query", "decimal_style", "persist_trace"}
TRACE_ID_PREFIX = "TRACE-"
MAX_TRACE_LIST_LIMIT = 100
MAX_RANGE_VALUES = 1000


def require_object(payload: Any) -> list[str]:
    if not isinstance(payload, dict):
        return ["payload must be an object"]
    return []


def reject_unknown_fields(payload: dict[str, Any], allowed: set[str]) -> list[str]:
    return [f"unknown field: {field}" for field in sorted(set(payload) - allowed)]


def validate_raw_payload(payload: dict[str, Any]) -> list[str]:
    errors = require_object(payload)
    if errors:
        return errors
    errors.extend(reject_unknown_fields(payload, RAW_FIELDS))
    if not isinstance(payload.get("query"), str) or not payload.get("query", "").strip():
        errors.append("query must be a non-empty string")
    errors.extend(validate_common_solve_fields(payload))
    return errors


def validate_rational_expression_payload(payload: dict[str, Any]) -> list[str]:
    errors = require_object(payload)
    if errors:
        return errors
    errors.extend(reject_unknown_fields(payload, RATIONAL_EXPRESSION_FIELDS))
    if not isinstance(payload.get("expression"), str) or not payload.get("expression", "").strip():
        errors.append("expression must be a non-empty string")
    persist_trace = payload.get("persist_trace", True)
    if not isinstance(persist_trace, bool):
        errors.append("persist_trace must be a boolean")
    return errors


def validate_linear_equation_preview_payload(payload: dict[str, Any]) -> list[str]:
    errors = require_object(payload)
    if errors:
        return errors
    errors.extend(reject_unknown_fields(payload, LINEAR_EQUATION_PREVIEW_FIELDS))
    if not isinstance(payload.get("expression"), str) or not payload.get("expression", "").strip():
        errors.append("expression must be a non-empty string")
    persist_trace = payload.get("persist_trace", True)
    if not isinstance(persist_trace, bool):
        errors.append("persist_trace must be a boolean")
    return errors


def validate_linear_equation_solver_payload(payload: dict[str, Any]) -> list[str]:
    errors = require_object(payload)
    if errors:
        return errors
    errors.extend(reject_unknown_fields(payload, LINEAR_EQUATION_SOLVER_FIELDS))
    if not isinstance(payload.get("expression"), str) or not payload.get("expression", "").strip():
        errors.append("expression must be a non-empty string")
    persist_trace = payload.get("persist_trace", True)
    if not isinstance(persist_trace, bool):
        errors.append("persist_trace must be a boolean")
    return errors


def validate_quadratic_equation_preview_payload(payload: dict[str, Any]) -> list[str]:
    errors = require_object(payload)
    if errors:
        return errors
    errors.extend(reject_unknown_fields(payload, QUADRATIC_EQUATION_PREVIEW_FIELDS))
    if not isinstance(payload.get("expression"), str) or not payload.get("expression", "").strip():
        errors.append("expression must be a non-empty string")
    persist_trace = payload.get("persist_trace", True)
    if not isinstance(persist_trace, bool):
        errors.append("persist_trace must be a boolean")
    return errors


def validate_quadratic_equation_solver_payload(payload: dict[str, Any]) -> list[str]:
    errors = require_object(payload)
    if errors:
        return errors
    errors.extend(reject_unknown_fields(payload, QUADRATIC_EQUATION_SOLVER_FIELDS))
    if not isinstance(payload.get("expression"), str) or not payload.get("expression", "").strip():
        errors.append("expression must be a non-empty string")
    persist_trace = payload.get("persist_trace", True)
    if not isinstance(persist_trace, bool):
        errors.append("persist_trace must be a boolean")
    return errors


def validate_sequence_payload(payload: dict[str, Any]) -> list[str]:
    errors = require_object(payload)
    if errors:
        return errors
    errors.extend(reject_unknown_fields(payload, SEQUENCE_FIELDS))
    sequence = payload.get("sequence")
    if not isinstance(sequence, list):
        errors.append("sequence must be a list")
    else:
        if len(sequence) < 2:
            errors.append("sequence must contain at least 2 values")
        has_bool = any(isinstance(value, bool) for value in sequence)
        has_non_numeric = any(
            not isinstance(value, bool) and not isinstance(value, (int, float))
            for value in sequence
        )
        if has_bool:
            errors.append("sequence values must not be booleans")
        if has_non_numeric:
            errors.append("sequence values must be integers or floats")
    next_values = payload.get("next_values", 3)
    if not isinstance(next_values, int) or isinstance(next_values, bool) or next_values < 0 or next_values > 50:
        errors.append("next_values must be an integer between 0 and 50")
    max_patterns = payload.get("max_patterns", 10)
    if not isinstance(max_patterns, int) or isinstance(max_patterns, bool) or max_patterns < 1 or max_patterns > 50:
        errors.append("max_patterns must be an integer between 1 and 50")
    return errors


def validate_range_payload(payload: dict[str, Any]) -> list[str]:
    errors = require_object(payload)
    if errors:
        return errors
    errors.extend(reject_unknown_fields(payload, RANGE_FIELDS))
    for field in ["start", "stop", "step"]:
        if not isinstance(payload.get(field), int) or isinstance(payload.get(field), bool):
            errors.append(f"{field} must be an integer")
    if errors:
        return errors
    if payload["step"] == 0:
        errors.append("step must not be zero")
    if payload["step"] > 0 and payload["start"] > payload["stop"]:
        errors.append("positive step requires start <= stop")
    if payload["step"] < 0 and payload["start"] < payload["stop"]:
        errors.append("negative step requires start >= stop")
    return errors


def validate_optimize_expression_payload(payload: dict[str, Any]) -> list[str]:
    errors = require_object(payload)
    if errors:
        return errors
    errors.extend(reject_unknown_fields(payload, OPTIMIZE_EXPRESSION_FIELDS))
    expression = payload.get("expression")
    if not isinstance(expression, str) or not expression.strip():
        errors.append("expression must be a non-empty string")
    elif not re.fullmatch(r"\s*[+-]?\d+(?:\.\d+)?(?:\s*\+\s*[+-]?\d+(?:\.\d+)?)+\s*", expression):
        errors.append("expression must be a repeated addition of numeric terms")
    return errors


def validate_structured_payload(payload: dict[str, Any]) -> list[str]:
    errors = require_object(payload)
    if errors:
        return errors
    errors.extend(reject_unknown_fields(payload, STRUCTURED_FIELDS))
    for field in [
        "original_user_query",
        "task_type",
        "normalized_expression",
        "operation_hint",
        "language",
        "requested_output",
    ]:
        if not isinstance(payload.get(field), str) or not payload.get(field, "").strip():
            errors.append(f"{field} must be a non-empty string")
    if payload.get("task_type") != "arithmetic":
        errors.append("task_type must be arithmetic")
    if payload.get("language") not in {"de", "en", "auto"}:
        errors.append("language must be de, en, or auto")
    if payload.get("requested_output") not in {"result", "explanation", "trace"}:
        errors.append("requested_output must be result, explanation, or trace")
    errors.extend(validate_common_solve_fields(payload))
    return errors


def validate_common_solve_fields(payload: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if payload.get("decimal_style", "auto") not in DECIMAL_STYLES:
        errors.append("decimal_style must be auto, dot, or comma")
    if not isinstance(payload.get("persist_trace", True), bool):
        errors.append("persist_trace must be a boolean")
    return errors


def validate_trace_lookup_payload(payload: dict[str, Any]) -> list[str]:
    errors = require_object(payload)
    if errors:
        return errors
    errors.extend(reject_unknown_fields(payload, {"trace_id"}))
    trace_id = payload.get("trace_id")
    if not isinstance(trace_id, str) or not trace_id.startswith(TRACE_ID_PREFIX):
        errors.append("trace_id must be a BRUCE trace id")
    return errors


def validate_trace_list_payload(payload: dict[str, Any]) -> list[str]:
    errors = require_object(payload)
    if errors:
        return errors
    errors.extend(reject_unknown_fields(payload, {"status", "limit"}))
    status = payload.get("status")
    if status is not None and status not in {"success", "safe_shutdown", "processing"}:
        errors.append("status must be success, safe_shutdown, or processing")
    limit = payload.get("limit", 20)
    if not isinstance(limit, int) or isinstance(limit, bool):
        errors.append("limit must be an integer")
    elif limit < 1 or limit > MAX_TRACE_LIST_LIMIT:
        errors.append("limit must be between 1 and 100")
    return errors


__all__ = [
    "MAX_RANGE_VALUES",
    "validate_raw_payload",
    "validate_rational_expression_payload",
    "validate_linear_equation_preview_payload",
    "validate_linear_equation_solver_payload",
    "validate_quadratic_equation_preview_payload",
    "validate_quadratic_equation_solver_payload",
    "validate_sequence_payload",
    "validate_range_payload",
    "validate_optimize_expression_payload",
    "validate_structured_payload",
    "validate_trace_lookup_payload",
    "validate_trace_list_payload",
]
