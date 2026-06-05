from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from ..calculator import evaluate_expression_no_eval, normalize_result, parse_number
from ..core import BruceCore
from ..linear_equation import detect_linear_equation, solve_linear_equation
from ..quadratic_equation import preview_quadratic_equation, solve_quadratic_equation
from ..rational_arithmetic import evaluate_rational_expression
from ..sequence_pattern import analyze_sequence
from ..trace_schema import mode_trace
from ..versioning import get_core_component_versions
from .schemas import MAX_RANGE_VALUES
from .schemas import validate_linear_equation_preview_payload
from .schemas import validate_linear_equation_solver_payload
from .schemas import validate_optimize_expression_payload
from .schemas import validate_quadratic_equation_preview_payload
from .schemas import validate_quadratic_equation_solver_payload
from .schemas import validate_range_payload
from .schemas import validate_rational_expression_payload
from .schemas import validate_raw_payload
from .schemas import validate_sequence_payload
from .schemas import validate_structured_payload
from .schemas import validate_trace_list_payload
from .schemas import validate_trace_lookup_payload
from .trace_access import invalid_request
from .trace_access import lookup_trace_inside_root
from .trace_access import sanitize_trace_record
from .trace_access import trace_root as resolve_trace_root

MCP_REPEATED_ADDITION_COMPONENT_ID = "mcp_repeated_addition_optimizer"
MCP_REPEATED_ADDITION_RULE_ID = "repeated_addition_to_multiplication"
MCP_REPEATED_ADDITION_VERSION = "v1"


def bruce_health() -> dict[str, Any]:
    return {
        "status": "ok",
        "bruce_importable": True,
        "mcp_adapter": "available",
    }


def bruce_capabilities() -> dict[str, Any]:
    return {
        "status": "success",
        "capabilities": [
            "basic_arithmetic",
            "addition",
            "subtraction",
            "multiplication",
            "division",
            "parentheses",
            "sequence_patterns",
            "range_generation",
            "repeated_addition_optimization",
            "decimal_comma",
            "decimal_dot",
            "scientific_notation",
            "german_basic_math_queries",
            "english_basic_math_queries",
            "safe_shutdown_on_invalid_input",
            "append_only_traces",
            "rational_arithmetic",
            "exact_decimal_rational_arithmetic",
            "linear_equation_preview",
            "linear_equation_solver",
            "quadratic_equation_preview",
            "quadratic_equation_solver",
        ],
        "rational_arithmetic": {
            "mode": "rational_arithmetic",
            "cli_flags": ["--exact", "--rational"],
            "claim_scope": "exact_rational_arithmetic_mvp",
            "supported_operators": ["+", "-", "*", "/", "^"],
            "supported_functions": ["sqrt", "root"],
            "exact_decimal_support": True,
        },
        "linear_equation_preview": {
            "mode": "linear_equation_mvp",
            "status": "preview",
            "supports": "recognition_only",
            "variable": "x",
            "solver": "not_enabled",
        },
        "linear_equation_solver": {
            "mode": "linear_equation_solver_mvp",
            "status": "active",
            "supports": "single_variable_linear_equations_only",
            "variable": "x",
            "verification": "substitution_required",
            "scope": "linear_only",
            "unsupported": ["quadratic_equations", "equation_systems", "powers", "functions", "cas"],
            "normalization": ["implicit_number_variable_multiplication", "implicit_number_parenthesis_multiplication"],
        },
        "quadratic_equation_preview": {
            "mode": "quadratic_equation_preview_mvp",
            "status": "preview",
            "supports": "quadratic_candidate_classification_only",
            "variable": "x",
            "solver": "separate_quadratic_equation_solver",
            "claim_scope": "quadratic_equation_preview_no_solution_claim",
            "unsupported": ["solving", "factored_expansion", "equation_systems", "functions", "cas"],
        },
        "quadratic_equation_solver": {
            "mode": "quadratic_equation_solver_mvp",
            "status": "active",
            "supports": "exact_rational_roots_only",
            "variable": "x",
            "verification": "substitution_required",
            "claim_scope": "quadratic_equation_solver_mvp",
            "unsupported": ["irrational_roots", "complex_roots", "factored_expansion", "equation_systems", "functions", "cas"],
        },
    }


def bruce_analyze_sequence(payload: dict[str, Any]) -> dict[str, Any]:
    errors = validate_sequence_payload(payload)
    if errors:
        return invalid_request(errors, pipeline="mcp_analyze_sequence", user_input=payload)

    result = analyze_sequence(
        payload["sequence"],
        options={
            "next_values": payload.get("next_values", 3),
            "max_patterns": payload.get("max_patterns", 10),
        },
    )
    trace = result.get("trace_meta")
    return {
        "status": "success" if result["status"] == "matched" else result["status"],
        "analysis": result,
        "pattern": _pattern_label(result.get("pattern_type"), result.get("formula")),
        "rule": _sequence_rule(result),
        "next_values": result.get("next_values", []),
        "trace_id": trace.get("trace_id") if isinstance(trace, dict) else None,
        "trace": trace,
    }


def bruce_generate_range(payload: dict[str, Any]) -> dict[str, Any]:
    errors = validate_range_payload(payload)
    if errors:
        return invalid_request(errors, pipeline="mcp_generate_range", user_input=payload)

    start = int(payload["start"])
    stop = int(payload["stop"])
    step = int(payload["step"])
    count = _inclusive_range_count(start, stop, step)
    if count > MAX_RANGE_VALUES:
        return invalid_request(
            [f"range would generate more than {MAX_RANGE_VALUES} values"],
            pipeline="mcp_generate_range",
            user_input=payload,
        )

    values = list(range(start, stop + 1, step)) if step > 0 else list(range(start, stop - 1, step))
    trace = mode_trace(
        pipeline="mcp_generate_range",
        mode="generate_range",
        status="success",
        user_input=payload,
        normalized_input={"start": start, "stop": stop, "step": step},
        result=values,
        output={"values": values},
        verification={"status": "range_bounds_checked"},
        claim_scope="generated_integer_range_only",
        extra={
            "limits": {"max_range_values": MAX_RANGE_VALUES},
            "complete": True,
        },
    )
    return {
        "status": "success",
        "start": start,
        "stop": stop,
        "step": step,
        "values": values,
        "trace_id": trace["trace_id"],
        "trace": trace,
    }


def bruce_optimize_expression(payload: dict[str, Any]) -> dict[str, Any]:
    errors = validate_optimize_expression_payload(payload)
    if errors:
        return invalid_request(errors, pipeline="mcp_optimize_expression", user_input=payload)

    expression = str(payload["expression"]).strip()
    terms = re.findall(r"[+-]?\d+(?:\.\d+)?", expression)
    try:
        values = [parse_number(term) for term in terms]
        result = normalize_result(evaluate_expression_no_eval(expression))
    except (ValueError, ZeroDivisionError):
        return invalid_request(
            ["expression must be a repeated addition of one numeric value"],
            pipeline="mcp_optimize_expression",
            user_input=payload,
        )

    if len(values) < 2 or not all(value == values[0] for value in values):
        return invalid_request(
            ["expression must be a repeated addition of one numeric value"],
            pipeline="mcp_optimize_expression",
            user_input=payload,
        )

    repeated_value = normalize_result(values[0])
    count = len(values)
    trace = mode_trace(
        pipeline="mcp_optimize_expression",
        mode="optimize_expression",
        status="success",
        user_input=payload,
        normalized_input=expression,
        result=result,
        output={"optimized_form": f"{count} * {_format_number(repeated_value)}", "result": result},
        verification={"status": "expression_evaluated_deterministically"},
        claim_scope="repeated_addition_to_multiplication_only",
        extra={
            "component_id": MCP_REPEATED_ADDITION_COMPONENT_ID,
            "component_version": MCP_REPEATED_ADDITION_VERSION,
            "component_versions": _mcp_optimizer_versions(),
            "rule_id": MCP_REPEATED_ADDITION_RULE_ID,
            "rule_version": MCP_REPEATED_ADDITION_VERSION,
            "applied_rules": [
                {
                    "rule_id": MCP_REPEATED_ADDITION_RULE_ID,
                    "rule_version": MCP_REPEATED_ADDITION_VERSION,
                }
            ],
            "terms": values,
            "count": count,
            "repeated_value": repeated_value,
        },
    )
    return {
        "status": "success",
        "input": expression,
        "optimized_form": f"{count} * {_format_number(repeated_value)}",
        "result": result,
        "rule": MCP_REPEATED_ADDITION_RULE_ID,
        "trace_id": trace["trace_id"],
        "trace": trace,
        "legacy_trace": {
            "terms": values,
            "count": count,
            "repeated_value": repeated_value,
        },
    }


def bruce_solve_rational_expression(
    payload: dict[str, Any],
    trace_root: Path | None = None,
) -> dict[str, Any]:
    errors = validate_rational_expression_payload(payload)
    if errors:
        return invalid_request(errors, pipeline="mcp_solve_rational_expression", user_input=payload)

    result = evaluate_rational_expression(str(payload["expression"]))
    trace = result.get("trace_meta")
    persisted_path = _persist_trace_if_requested(
        trace=trace,
        persist_trace=bool(payload.get("persist_trace", True)),
        trace_root=trace_root,
    )

    result["trace_id"] = trace.get("trace_id") if isinstance(trace, dict) else None
    result["persisted_trace_path"] = str(persisted_path) if persisted_path else None
    return result


def bruce_preview_linear_equation(
    payload: dict[str, Any],
    trace_root: Path | None = None,
) -> dict[str, Any]:
    errors = validate_linear_equation_preview_payload(payload)
    if errors:
        return invalid_request(errors, pipeline="mcp_preview_linear_equation", user_input=payload)

    result = detect_linear_equation(str(payload["expression"]))
    trace = result.get("trace_meta")
    persisted_path = _persist_trace_if_requested(
        trace=trace,
        persist_trace=bool(payload.get("persist_trace", True)),
        trace_root=trace_root,
    )
    result["trace_id"] = trace.get("trace_id") if isinstance(trace, dict) else None
    result["persisted_trace_path"] = str(persisted_path) if persisted_path else None
    return result


def bruce_solve_linear_equation(
    payload: dict[str, Any],
    trace_root: Path | None = None,
) -> dict[str, Any]:
    errors = validate_linear_equation_solver_payload(payload)
    if errors:
        return invalid_request(errors, pipeline="mcp_solve_linear_equation", user_input=payload)

    result = solve_linear_equation(str(payload["expression"]))
    trace = result.get("trace_meta")
    persisted_path = _persist_trace_if_requested(
        trace=trace,
        persist_trace=bool(payload.get("persist_trace", True)),
        trace_root=trace_root,
    )
    result["trace_id"] = trace.get("trace_id") if isinstance(trace, dict) else None
    result["persisted_trace_path"] = str(persisted_path) if persisted_path else None
    return result


def bruce_preview_quadratic_equation(
    payload: dict[str, Any],
    trace_root: Path | None = None,
) -> dict[str, Any]:
    errors = validate_quadratic_equation_preview_payload(payload)
    if errors:
        return invalid_request(errors, pipeline="mcp_preview_quadratic_equation", user_input=payload)

    result = preview_quadratic_equation(str(payload["expression"]))
    trace = result.get("trace_meta")
    persisted_path = _persist_trace_if_requested(
        trace=trace,
        persist_trace=bool(payload.get("persist_trace", True)),
        trace_root=trace_root,
    )
    result["trace_id"] = trace.get("trace_id") if isinstance(trace, dict) else None
    result["persisted_trace_path"] = str(persisted_path) if persisted_path else None
    return result


def bruce_solve_quadratic_equation(
    payload: dict[str, Any],
    trace_root: Path | None = None,
) -> dict[str, Any]:
    errors = validate_quadratic_equation_solver_payload(payload)
    if errors:
        return invalid_request(errors, pipeline="mcp_solve_quadratic_equation", user_input=payload)

    result = solve_quadratic_equation(str(payload["expression"]))
    trace = result.get("trace_meta")
    persisted_path = _persist_trace_if_requested(
        trace=trace,
        persist_trace=bool(payload.get("persist_trace", True)),
        trace_root=trace_root,
    )
    result["trace_id"] = trace.get("trace_id") if isinstance(trace, dict) else None
    result["persisted_trace_path"] = str(persisted_path) if persisted_path else None
    return result


def bruce_solve_raw(
    payload: dict[str, Any],
    repo_root: Path | None = None,
    trace_root: Path | None = None,
) -> dict[str, Any]:
    errors = validate_raw_payload(payload)
    if errors:
        return invalid_request(errors, pipeline="mcp_solve_raw", user_input=payload)

    query = str(payload["query"])
    decimal_style = str(payload.get("decimal_style", "auto"))
    persist_trace = bool(payload.get("persist_trace", True))
    core = BruceCore(repo_root=repo_root, decimal_style=decimal_style)
    processed = core.process(query)
    return _build_solve_response(
        core=core,
        processed_output=processed.output,
        trace=processed.trace,
        persist_trace=persist_trace,
        trace_root=trace_root,
    )


def bruce_solve_structured(
    payload: dict[str, Any],
    repo_root: Path | None = None,
    trace_root: Path | None = None,
) -> dict[str, Any]:
    errors = validate_structured_payload(payload)
    if errors:
        return invalid_request(errors, pipeline="mcp_solve_structured", user_input=payload)

    normalized_expression = str(payload["normalized_expression"])
    decimal_style = str(payload.get("decimal_style", "auto"))
    persist_trace = bool(payload.get("persist_trace", True))
    core = BruceCore(repo_root=repo_root, decimal_style=decimal_style)
    processed = core.process(normalized_expression)
    processed.trace["mcp_request_context"] = {
        "original_user_query": payload["original_user_query"],
        "task_type": payload["task_type"],
        "normalized_expression": normalized_expression,
        "operation_hint": payload["operation_hint"],
        "language": payload["language"],
        "requested_output": payload["requested_output"],
    }
    return _build_solve_response(
        core=core,
        processed_output=processed.output,
        trace=processed.trace,
        persist_trace=persist_trace,
        trace_root=trace_root,
        explanation_context={
            "task_type": payload["task_type"],
            "requested_output": payload["requested_output"],
            "original_user_query": payload["original_user_query"],
        },
    )


def bruce_get_trace(
    payload: dict[str, Any],
    repo_root: Path | None = None,
    trace_root: Path | None = None,
) -> dict[str, Any]:
    errors = validate_trace_lookup_payload(payload)
    if errors:
        return invalid_request(errors, pipeline="mcp_get_trace", user_input=payload)

    root = resolve_trace_root(repo_root, trace_root)
    trace_id = str(payload["trace_id"])
    trace = lookup_trace_inside_root(trace_id, root)
    if trace is None:
        return {"status": "success", "found": False, "trace_id": trace_id, "trace": None}
    return {"status": "success", "found": True, "trace_id": trace_id, "trace": trace}


def bruce_list_traces(
    payload: dict[str, Any],
    repo_root: Path | None = None,
    trace_root: Path | None = None,
) -> dict[str, Any]:
    errors = validate_trace_list_payload(payload)
    if errors:
        return invalid_request(errors, pipeline="mcp_list_traces", user_input=payload)

    root = resolve_trace_root(repo_root, trace_root)
    limit = int(payload.get("limit", 20))
    status = payload.get("status")
    core = BruceCore(repo_root=repo_root)
    records = core.list_trace_records(
        trace_root=root,
        status=str(status) if status else None,
        limit=limit,
    )
    return {
        "status": "success",
        "records": [sanitize_trace_record(record, root) for record in records],
    }


def _persist_trace_if_requested(
    *,
    trace: Any,
    persist_trace: bool,
    trace_root: Path | None,
) -> Path | None:
    if not persist_trace or not isinstance(trace, dict):
        return None
    core = BruceCore()
    return core.persist_trace_append_only(trace, trace_root=trace_root)


def _build_solve_response(
    core: BruceCore,
    processed_output: str,
    trace: dict[str, Any],
    persist_trace: bool,
    trace_root: Path | None,
    explanation_context: dict[str, Any] | None = None,
) -> dict[str, Any]:
    persisted_path = None
    if persist_trace:
        persisted_path = core.persist_trace_append_only(trace, trace_root=trace_root)

    response = {
        "status": trace.get("status", "safe_shutdown"),
        "result_text": processed_output,
        "result": trace.get("result"),
        "trace_id": trace.get("trace_id"),
        "trace": trace,
        "persisted_trace_path": str(persisted_path) if persisted_path else None,
    }
    if explanation_context is not None:
        response["explanation_payload"] = {
            **explanation_context,
            "operation": trace.get("operation"),
            "expression": (trace.get("slots") or {}).get("expression")
            or (trace.get("mcp_request_context") or {}).get("normalized_expression"),
            "result": trace.get("result"),
            "trace_id": trace.get("trace_id"),
            "status": trace.get("status"),
        }
    return response


def _mcp_optimizer_versions() -> list[dict[str, str]]:
    wanted = {MCP_REPEATED_ADDITION_COMPONENT_ID, MCP_REPEATED_ADDITION_RULE_ID}
    return [item for item in get_core_component_versions() if item.get("component_id") in wanted]


def _inclusive_range_count(start: int, stop: int, step: int) -> int:
    distance = abs(stop - start)
    return distance // abs(step) + 1


def _pattern_label(pattern_type: Any, formula: Any) -> str | None:
    if pattern_type == "arithmetic":
        return "arithmetische Folge"
    if pattern_type == "geometric":
        return "geometrische Folge"
    if pattern_type == "quadratic" and formula == "a_n = 1*n^2 + 0*n + 0":
        return "Quadratzahlen"
    if pattern_type == "quadratic":
        return "quadratische Folge"
    return str(pattern_type) if pattern_type else None


def _sequence_rule(result: dict[str, Any]) -> str | None:
    pattern_type = result.get("pattern_type")
    matched_patterns = result.get("matched_patterns") or []
    if pattern_type == "quadratic" and result.get("formula") == "a_n = 1*n^2 + 0*n + 0":
        return "n^2"
    if pattern_type == "constant":
        zero_difference = _matched_pattern_parameter(matched_patterns, "arithmetic", "difference")
        if zero_difference == 0:
            return _format_signed_number(zero_difference, positive_prefix="+")
    for pattern in matched_patterns:
        if not isinstance(pattern, dict) or pattern.get("type") != pattern_type:
            continue
        parameters = pattern.get("parameters") or {}
        if pattern_type == "arithmetic" and "difference" in parameters:
            return _format_signed_number(parameters["difference"], positive_prefix="+")
        if pattern_type == "geometric" and "ratio" in parameters:
            return f"*{_format_number(parameters['ratio'])}"
    return result.get("formula")


def _matched_pattern_parameter(patterns: Any, pattern_type: str, parameter_name: str) -> Any:
    for pattern in patterns:
        if not isinstance(pattern, dict) or pattern.get("type") != pattern_type:
            continue
        parameters = pattern.get("parameters") or {}
        if parameter_name in parameters:
            return parameters[parameter_name]
    return None


def _format_number(value: Any) -> str:
    normalized = normalize_result(value) if isinstance(value, (int, float)) else value
    return str(normalized)


def _format_signed_number(value: Any, positive_prefix: str = "+") -> str:
    if not isinstance(value, (int, float)):
        return str(value)
    normalized = normalize_result(value)
    if normalized < 0:
        return str(normalized)
    return f"{positive_prefix}{normalized}"


__all__ = [
    "bruce_health",
    "bruce_capabilities",
    "bruce_analyze_sequence",
    "bruce_generate_range",
    "bruce_optimize_expression",
    "bruce_solve_rational_expression",
    "bruce_preview_linear_equation",
    "bruce_solve_linear_equation",
    "bruce_preview_quadratic_equation",
    "bruce_solve_quadratic_equation",
    "bruce_solve_raw",
    "bruce_solve_structured",
    "bruce_get_trace",
    "bruce_list_traces",
]
