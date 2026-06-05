from __future__ import annotations

from typing import Any

from .trace_schema import build_trace_meta

MODE = "quadratic_equation_preview_mvp"
SOLVER_MODE = "quadratic_equation_solver_mvp"
CLAIM_SCOPE_PREVIEW = "quadratic_equation_preview_no_solution_claim"
CLAIM_SCOPE_SOLVER = "quadratic_equation_solver_mvp"
CLAIM_SCOPE_SAFE_SHUTDOWN = "no_claim_safe_shutdown"
SOLVER_CONTRACT_STATUS = "inactive_preview_only"
ACTIVE_SOLVER_CONTRACT_STATUS = "active_rational_roots_only"
SOLVER_CONTRACT_DOC = "docs/QUADRATIC_SOLVER_CONTRACT.md"

ERROR_MESSAGES = {
    "QUADRATIC_EQUATION_EMPTY_INPUT": "quadratic equation input is empty",
    "QUADRATIC_EQUATION_MISSING_EQUALS": "quadratic equation input must contain exactly one equals sign",
    "QUADRATIC_EQUATION_MULTIPLE_EQUALS": "quadratic equation input contains more than one equals sign",
    "QUADRATIC_EQUATION_EMPTY_SIDE": "quadratic equation input has an empty side",
    "QUADRATIC_EQUATION_MISSING_VARIABLE": "quadratic equation input must contain variable x",
    "QUADRATIC_EQUATION_UNSUPPORTED_VARIABLE": "only variable x is supported in the quadratic preview MVP",
    "QUADRATIC_EQUATION_UNSUPPORTED_FUNCTION": "functions are outside the quadratic preview MVP scope",
    "QUADRATIC_EQUATION_UNSUPPORTED_DEGREE": "polynomial degree above two is outside the quadratic preview MVP scope",
    "QUADRATIC_EQUATION_UNSUPPORTED_DIVISION_BY_VARIABLE": "division by a variable expression is outside the quadratic preview MVP scope",
    "QUADRATIC_EQUATION_DIVISION_BY_ZERO": "division by zero is not allowed",
    "QUADRATIC_EQUATION_UNSUPPORTED_POWER": "only x^2 is supported in the quadratic preview MVP",
    "QUADRATIC_EQUATION_PARSE_ERROR": "quadratic equation expression could not be parsed",
    "QUADRATIC_EQUATION_UNSUPPORTED_TOKEN": "quadratic equation expression contains an unsupported token",
}


def solver_contract_payload(*, active: bool) -> dict[str, Any]:
    return {
        "status": ACTIVE_SOLVER_CONTRACT_STATUS if active else SOLVER_CONTRACT_STATUS,
        "document": SOLVER_CONTRACT_DOC,
        "solution_claims_allowed": active,
        "scope": "rational_roots_only" if active else "preview_only",
        "required_before_activation": [
            "exact_standard_form",
            "real_solution_classification",
            "candidate_roots",
            "substitution_verification",
            "claim_scope_upgrade",
        ],
        "verification_required": "verified_by_substitution",
        "preview_only_fields": ["standard_form", "discriminant_preview"],
        "note": (
            "quadratic solver may claim only exact rational roots after substitution verification"
            if active
            else "quadratic solver is not active; preview output must not contain roots"
        ),
    }


def solver_not_solved_update(
    trace: list[dict[str, Any]],
    note: str,
    *,
    proof_steps: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    return {
        "status": "unsupported_solution_type",
        "result": None,
        "verification": {"status": "not_reached"},
        "claim_scope": CLAIM_SCOPE_SAFE_SHUTDOWN,
        "note": note,
        "trace": trace,
        "proof_steps": proof_steps if proof_steps is not None else [],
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


def attach_trace_meta(result: dict[str, Any], *, mode: str) -> dict[str, Any]:
    trace_meta = build_trace_meta(
        pipeline=mode,
        mode=mode,
        status=str(result.get("status")),
        user_input=result.get("input"),
        normalized_input=result.get("normalized_input"),
        steps=result.get("trace") if isinstance(result.get("trace"), list) else [],
        output=None,
        result=None,
        verification=result.get("verification"),
        claim_scope=str(result.get("claim_scope")),
        extra={
            "classification": result.get("classification"),
            "degree": result.get("degree"),
            "standard_form": result.get("standard_form"),
            "discriminant_preview": result.get("discriminant_preview"),
            "solver_contract": result.get("solver_contract"),
            "proof_steps": result.get("proof_steps"),
            "variable": result.get("variable"),
        },
    )
    result["trace_meta"] = trace_meta
    result["canonical_trace"] = trace_meta
    return result


def error_result_from_extraction(
    input_text: Any,
    normalized_input: str,
    trace: list[dict[str, Any]],
    extraction: dict[str, Any],
    lhs: str,
    rhs: str,
) -> dict[str, Any]:
    error = extraction.get("error") if isinstance(extraction.get("error"), dict) else {}
    code = str(error.get("code") or "QUADRATIC_EQUATION_PARSE_ERROR")
    return error_result(
        input_text,
        normalized_input,
        trace,
        status=str(extraction.get("status") or "invalid_input"),
        code=code,
        failed_at="parse_quadratic_side",
        lhs=lhs,
        rhs=rhs,
    )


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
        extra={"lhs": lhs, "rhs": rhs, "variable": "x" if "x" in normalized_input else None},
    )
    return {
        "status": status,
        "mode": MODE,
        "input": input_text,
        "normalized_input": normalized_input,
        "lhs": lhs,
        "rhs": rhs,
        "variable": "x" if "x" in normalized_input else None,
        "classification": None,
        "degree": None,
        "standard_form": None,
        "solver_contract": solver_contract_payload(active=False),
        "result": None,
        "trace": trace,
        "trace_meta": trace_meta,
        "canonical_trace": trace_meta,
        "verification": {"status": "not_reached"},
        "claim_scope": CLAIM_SCOPE_SAFE_SHUTDOWN,
        "error": {"code": code, "message": message},
    }


__all__ = [
    "MODE",
    "SOLVER_MODE",
    "CLAIM_SCOPE_PREVIEW",
    "CLAIM_SCOPE_SOLVER",
    "CLAIM_SCOPE_SAFE_SHUTDOWN",
    "ERROR_MESSAGES",
    "solver_contract_payload",
    "solver_not_solved_update",
    "prefix_trace",
    "attach_trace_meta",
    "error_result_from_extraction",
    "error_result",
]
