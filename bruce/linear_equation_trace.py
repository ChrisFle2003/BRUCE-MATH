from __future__ import annotations

from typing import Any

from .trace_schema import build_trace_meta

MODE = "linear_equation_mvp"
SOLVER_MODE = "linear_equation_solver_mvp"
CLAIM_SCOPE_RECOGNIZED = "linear_equation_recognition_mvp"
CLAIM_SCOPE_EXTRACTED = "linear_form_extraction_mvp"
CLAIM_SCOPE_SOLVED = "linear_equation_solver_mvp"
CLAIM_SCOPE_SAFE_SHUTDOWN = "no_claim_safe_shutdown"
COMPONENT_VERSIONS = [
    {"component_id": "linear_equation_solver_mvp", "version": "v1"},
    {"component_id": "linear_equation_parser_mvp", "version": "v1"},
]

ERROR_MESSAGES = {
    "LINEAR_EQUATION_EMPTY_INPUT": "linear equation input is empty",
    "LINEAR_EQUATION_MISSING_EQUALS": "linear equation input must contain exactly one equals sign",
    "LINEAR_EQUATION_MULTIPLE_EQUALS": "linear equation input contains more than one equals sign",
    "LINEAR_EQUATION_EMPTY_SIDE": "linear equation input has an empty side",
    "LINEAR_EQUATION_MISSING_VARIABLE": "linear equation input must contain variable x",
    "LINEAR_EQUATION_UNSUPPORTED_VARIABLE": "only variable x is supported in the linear equation MVP",
    "LINEAR_EQUATION_UNSUPPORTED_NONLINEAR_TERM": "nonlinear terms are outside the linear equation MVP scope",
    "LINEAR_EQUATION_UNSUPPORTED_FUNCTION": "functions are outside the linear equation MVP scope",
    "LINEAR_EQUATION_UNSUPPORTED_POWER": "powers are outside the linear equation MVP scope",
    "LINEAR_EQUATION_NOT_IMPLEMENTED": "linear term extraction is not implemented",
    "LINEAR_EQUATION_SOLVER_VERIFICATION_FAILED": "linear equation solution verification failed",
    "LINEAR_EQUATION_UNSUPPORTED_DIVISION_BY_VARIABLE": "division by a variable expression is outside the linear equation MVP scope",
    "LINEAR_EQUATION_UNSUPPORTED_NONLINEAR_MULTIPLICATION": "nonlinear multiplication is outside the linear equation MVP scope",
    "LINEAR_EQUATION_DIVISION_BY_ZERO": "division by zero is not allowed",
    "LINEAR_EQUATION_PARSE_ERROR": "linear equation expression could not be parsed",
    "LINEAR_EQUATION_UNSUPPORTED_TOKEN": "linear equation expression contains an unsupported token",
    "LINEAR_EQUATION_UNSUPPORTED_PARENTHESES": "parentheses are unsupported in this linear equation expression",
}


def prefix_trace(raw_trace: Any, prefix: str) -> list[dict[str, Any]]:
    if not isinstance(raw_trace, list):
        return []
    prefixed: list[dict[str, Any]] = []
    for item in raw_trace:
        if not isinstance(item, dict):
            continue
        copied = dict(item)
        step = copied.get("step")
        copied["step"] = f"{prefix}.{step}" if isinstance(step, str) else prefix
        prefixed.append(copied)
    return prefixed


def attach_solver_trace_meta(result: dict[str, Any]) -> dict[str, Any]:
    trace_meta = build_trace_meta(
        pipeline=SOLVER_MODE,
        mode=SOLVER_MODE,
        status=str(result.get("status")),
        user_input=result.get("input"),
        normalized_input=result.get("normalized_input"),
        steps=result.get("trace") if isinstance(result.get("trace"), list) else [],
        output=(result.get("result") or {}).get("text") if isinstance(result.get("result"), dict) else None,
        result=result.get("result"),
        verification=result.get("verification"),
        claim_scope=str(result.get("claim_scope")),
        extra={
            "prepared_text": result.get("prepared_text"),
            "simplified_text": result.get("simplified_text"),
            "canonical_text": result.get("canonical_text"),
            "lhs": result.get("lhs"),
            "rhs": result.get("rhs"),
            "normal_form": result.get("normal_form"),
            "variable": result.get("variable"),
            "proof_steps": result.get("proof_steps"),
            "component_versions": list(COMPONENT_VERSIONS),
        },
    )
    result["trace_meta"] = trace_meta
    result["canonical_trace"] = trace_meta
    result["component_versions"] = list(COMPONENT_VERSIONS)
    return result


def solver_error_from_result(
    input_text: Any,
    result: dict[str, Any],
    trace: list[dict[str, Any]],
    *,
    normalized_input: str | None = None,
    lhs: str | None = None,
    rhs: str | None = None,
) -> dict[str, Any]:
    error = result.get("error") if isinstance(result.get("error"), dict) else {}
    code = str(error.get("code") or "LINEAR_EQUATION_PARSE_ERROR")
    result_lhs = result.get("lhs")
    result_rhs = result.get("rhs")
    return solver_error(
        input_text,
        normalized_input or str(result.get("normalized_input") or ""),
        trace,
        code=code,
        failed_at="solve_linear_equation",
        status=str(result.get("status") or "invalid_input"),
        lhs=lhs or (result_lhs if isinstance(result_lhs, str) else None),
        rhs=rhs or (result_rhs if isinstance(result_rhs, str) else None),
    )


def solver_error(
    input_text: Any,
    normalized_input: str,
    trace: list[dict[str, Any]],
    *,
    code: str,
    failed_at: str,
    status: str = "invalid_input",
    lhs: str | None = None,
    rhs: str | None = None,
) -> dict[str, Any]:
    message = ERROR_MESSAGES.get(code, code)
    trace_meta = build_trace_meta(
        pipeline=SOLVER_MODE,
        mode=SOLVER_MODE,
        status="safe_shutdown",
        user_input=input_text,
        normalized_input=normalized_input,
        steps=trace,
        output=None,
        result=None,
        verification={"status": "not_reached"},
        failed_at=failed_at,
        safe_shutdown_reason=code,
        error_code=code,
        error_message=message,
        claim_scope=CLAIM_SCOPE_SAFE_SHUTDOWN,
        extra={
            "lhs": lhs,
            "rhs": rhs,
            "variable": "x" if "x" in normalized_input else None,
            "component_versions": list(COMPONENT_VERSIONS),
        },
    )
    return {
        "status": status,
        "mode": SOLVER_MODE,
        "input": input_text,
        "normalized_input": normalized_input,
        "lhs": lhs,
        "rhs": rhs,
        "variable": "x" if "x" in normalized_input else None,
        "normal_form": None,
        "result": None,
        "trace": trace,
        "trace_meta": trace_meta,
        "canonical_trace": trace_meta,
        "component_versions": list(COMPONENT_VERSIONS),
        "verification": {"status": "not_reached"},
        "claim_scope": CLAIM_SCOPE_SAFE_SHUTDOWN,
        "error": {"code": code, "message": message},
    }


def linear_terms_error(
    input_text: Any,
    normalized_input: str,
    trace: list[dict[str, Any]],
    *,
    status: str,
    code: str,
    failed_at: str,
) -> dict[str, Any]:
    message = ERROR_MESSAGES.get(code, code)
    trace_meta = build_trace_meta(
        pipeline=MODE,
        mode=MODE,
        status="safe_shutdown",
        user_input=input_text,
        normalized_input=normalized_input,
        steps=trace,
        output=None,
        result=None,
        verification={"status": "not_reached"},
        failed_at=failed_at,
        safe_shutdown_reason=code,
        error_code=code,
        error_message=message,
        claim_scope=CLAIM_SCOPE_SAFE_SHUTDOWN,
        extra={"component_versions": list(COMPONENT_VERSIONS)},
    )
    return {
        "status": status,
        "mode": MODE,
        "input": input_text,
        "normalized_input": normalized_input,
        "coefficient": None,
        "constant": None,
        "trace": trace,
        "trace_meta": trace_meta,
        "canonical_trace": trace_meta,
        "component_versions": list(COMPONENT_VERSIONS),
        "verification": {"status": "not_reached"},
        "claim_scope": CLAIM_SCOPE_SAFE_SHUTDOWN,
        "error": {"code": code, "message": message},
    }


def error_result(
    input_text: Any,
    normalized_input: str,
    trace: list[dict[str, Any]],
    *,
    status: str,
    code: str,
    failed_at: str,
    lhs: str | None = None,
    rhs: str | None = None,
) -> dict[str, Any]:
    message = ERROR_MESSAGES.get(code, code)
    trace_meta = build_trace_meta(
        pipeline=MODE,
        mode=MODE,
        status="safe_shutdown",
        user_input=input_text,
        normalized_input=normalized_input,
        steps=trace,
        output=None,
        result=None,
        verification={"status": "not_reached"},
        failed_at=failed_at,
        safe_shutdown_reason=code,
        error_code=code,
        error_message=message,
        claim_scope=CLAIM_SCOPE_SAFE_SHUTDOWN,
        extra={
            "lhs": lhs,
            "rhs": rhs,
            "variable": None,
            "component_versions": list(COMPONENT_VERSIONS),
        },
    )
    return {
        "status": status,
        "mode": MODE,
        "input": input_text,
        "normalized_input": normalized_input,
        "lhs": lhs,
        "rhs": rhs,
        "variable": None,
        "result": None,
        "trace": trace,
        "trace_meta": trace_meta,
        "canonical_trace": trace_meta,
        "component_versions": list(COMPONENT_VERSIONS),
        "verification": {"status": "not_reached"},
        "claim_scope": CLAIM_SCOPE_SAFE_SHUTDOWN,
        "error": {
            "code": code,
            "message": message,
        },
    }


__all__ = [
    "MODE",
    "SOLVER_MODE",
    "CLAIM_SCOPE_RECOGNIZED",
    "CLAIM_SCOPE_EXTRACTED",
    "CLAIM_SCOPE_SOLVED",
    "CLAIM_SCOPE_SAFE_SHUTDOWN",
    "COMPONENT_VERSIONS",
    "ERROR_MESSAGES",
    "prefix_trace",
    "attach_solver_trace_meta",
    "solver_error_from_result",
    "solver_error",
    "linear_terms_error",
    "error_result",
]
