from __future__ import annotations

from fractions import Fraction
from typing import Any

from .algebra_simplifier import simplify_expression
from .linear_equation_parser import LinearForm
from .linear_equation_parser import LinearParseError as _LinearParseError
from .linear_equation_parser import LinearSideParser as _LinearSideParser
from .linear_equation_parser import check_linear_side_scope as _check_linear_side_scope
from .linear_equation_parser import check_unsupported_function as _check_unsupported_function
from .linear_equation_parser import check_unsupported_scope as _check_unsupported_scope
from .linear_equation_parser import check_variable_scope as _check_variable_scope
from .linear_equation_parser import normalize_input as _normalize_input
from .linear_equation_parser import prepare_linear_side_for_parser as _prepare_linear_side_for_parser
from .linear_equation_parser import split_normalized_equation as _split_normalized_equation
from .linear_equation_parser import tokenize_linear_side as _tokenize_linear_side
from .linear_equation_trace import CLAIM_SCOPE_EXTRACTED
from .linear_equation_trace import CLAIM_SCOPE_RECOGNIZED
from .linear_equation_trace import CLAIM_SCOPE_SOLVED
from .linear_equation_trace import COMPONENT_VERSIONS
from .linear_equation_trace import MODE
from .linear_equation_trace import SOLVER_MODE
from .linear_equation_trace import attach_solver_trace_meta as _attach_solver_trace_meta
from .linear_equation_trace import error_result as _error_result
from .linear_equation_trace import linear_terms_error as _linear_terms_error
from .linear_equation_trace import prefix_trace as _prefix_trace
from .linear_equation_trace import solver_error as _solver_error
from .linear_equation_trace import solver_error_from_result as _solver_error_from_result
from .rational_arithmetic import rational_to_string
from .trace_schema import build_trace_meta

def detect_linear_equation(expression: str) -> dict[str, Any]:
    trace: list[dict[str, Any]] = []
    normalized_input = _normalize_input(expression) if isinstance(expression, str) else ""

    if not isinstance(expression, str) or not normalized_input:
        trace.append({"step": "validate_input", "status": "error", "reason": "LINEAR_EQUATION_EMPTY_INPUT"})
        return _error_result(
            expression,
            normalized_input,
            trace,
            status="invalid_input",
            code="LINEAR_EQUATION_EMPTY_INPUT",
            failed_at="validate_input",
        )
    trace.append({"step": "validate_input", "status": "ok"})

    equals_count = normalized_input.count("=")
    if equals_count == 0:
        trace.append({"step": "split_equation", "status": "error", "reason": "LINEAR_EQUATION_MISSING_EQUALS"})
        return _error_result(
            expression,
            normalized_input,
            trace,
            status="invalid_input",
            code="LINEAR_EQUATION_MISSING_EQUALS",
            failed_at="split_equation",
        )
    if equals_count > 1:
        trace.append({"step": "split_equation", "status": "error", "reason": "LINEAR_EQUATION_MULTIPLE_EQUALS"})
        return _error_result(
            expression,
            normalized_input,
            trace,
            status="invalid_input",
            code="LINEAR_EQUATION_MULTIPLE_EQUALS",
            failed_at="split_equation",
        )

    lhs, rhs = _split_normalized_equation(normalized_input)
    if not lhs or not rhs:
        trace.append({"step": "split_equation", "status": "error", "reason": "LINEAR_EQUATION_EMPTY_SIDE"})
        return _error_result(
            expression,
            normalized_input,
            trace,
            status="invalid_input",
            code="LINEAR_EQUATION_EMPTY_SIDE",
            failed_at="split_equation",
            lhs=lhs,
            rhs=rhs,
        )
    trace.append({"step": "split_equation", "status": "ok"})

    function_error = _check_unsupported_function(normalized_input)
    if function_error is not None:
        trace.append({"step": "scope_check", "status": "error", "reason": function_error})
        return _error_result(
            expression,
            normalized_input,
            trace,
            status="unsupported_expression",
            code=function_error,
            failed_at="scope_check",
            lhs=lhs,
            rhs=rhs,
        )

    variable_check = _check_variable_scope(normalized_input)
    if variable_check is not None:
        trace.append({"step": "detect_variable", "status": "error", "reason": variable_check})
        return _error_result(
            expression,
            normalized_input,
            trace,
            status="unsupported_expression" if variable_check == "LINEAR_EQUATION_UNSUPPORTED_VARIABLE" else "invalid_input",
            code=variable_check,
            failed_at="detect_variable",
            lhs=lhs,
            rhs=rhs,
        )
    trace.append({"step": "detect_variable", "status": "ok", "variable": "x"})

    scope_error = _check_unsupported_scope(normalized_input)
    if scope_error is not None:
        trace.append({"step": "scope_check", "status": "error", "reason": scope_error})
        return _error_result(
            expression,
            normalized_input,
            trace,
            status="unsupported_expression",
            code=scope_error,
            failed_at="scope_check",
            lhs=lhs,
            rhs=rhs,
        )
    trace.append({"step": "scope_check", "status": "ok"})

    result = {
        "status": "recognized",
        "mode": MODE,
        "input": expression,
        "normalized_input": normalized_input,
        "lhs": lhs,
        "rhs": rhs,
        "variable": "x",
        "result": None,
        "trace": trace,
        "verification": {"status": "recognized_not_solved"},
        "claim_scope": CLAIM_SCOPE_RECOGNIZED,
        "note": "solving is not implemented in this sprint",
    }
    trace_meta = build_trace_meta(
        pipeline=MODE,
        mode=MODE,
        status="recognized",
        user_input=expression,
        normalized_input=normalized_input,
        steps=trace,
        output=None,
        result=None,
        verification=result["verification"],
        claim_scope=CLAIM_SCOPE_RECOGNIZED,
        extra={"lhs": lhs, "rhs": rhs, "variable": "x"},
    )
    result["trace_meta"] = trace_meta
    result["canonical_trace"] = trace_meta
    return result


def split_equation(expression: str) -> dict[str, Any]:
    trace: list[dict[str, Any]] = []
    normalized_input = _normalize_input(expression) if isinstance(expression, str) else ""
    if not isinstance(expression, str) or not normalized_input:
        trace.append({"step": "validate_input", "status": "error", "reason": "LINEAR_EQUATION_EMPTY_INPUT"})
        return _error_result(
            expression,
            normalized_input,
            trace,
            status="invalid_input",
            code="LINEAR_EQUATION_EMPTY_INPUT",
            failed_at="validate_input",
        )
    trace.append({"step": "validate_input", "status": "ok"})

    equals_count = normalized_input.count("=")
    if equals_count == 0:
        trace.append({"step": "split_equation", "status": "error", "reason": "LINEAR_EQUATION_MISSING_EQUALS"})
        return _error_result(
            expression,
            normalized_input,
            trace,
            status="invalid_input",
            code="LINEAR_EQUATION_MISSING_EQUALS",
            failed_at="split_equation",
        )
    if equals_count > 1:
        trace.append({"step": "split_equation", "status": "error", "reason": "LINEAR_EQUATION_MULTIPLE_EQUALS"})
        return _error_result(
            expression,
            normalized_input,
            trace,
            status="invalid_input",
            code="LINEAR_EQUATION_MULTIPLE_EQUALS",
            failed_at="split_equation",
        )

    lhs, rhs = _split_normalized_equation(normalized_input)
    if not lhs or not rhs:
        trace.append({"step": "split_equation", "status": "error", "reason": "LINEAR_EQUATION_EMPTY_SIDE"})
        return _error_result(
            expression,
            normalized_input,
            trace,
            status="invalid_input",
            code="LINEAR_EQUATION_EMPTY_SIDE",
            failed_at="split_equation",
            lhs=lhs,
            rhs=rhs,
        )
    trace.append({"step": "split_equation", "status": "ok"})
    result = {
        "status": "recognized",
        "mode": MODE,
        "input": expression,
        "normalized_input": normalized_input,
        "lhs": lhs,
        "rhs": rhs,
        "trace": trace,
        "verification": {"status": "split_not_solved"},
        "claim_scope": "linear_equation_split_mvp",
    }
    trace_meta = build_trace_meta(
        pipeline=MODE,
        mode=MODE,
        status="recognized",
        user_input=expression,
        normalized_input=normalized_input,
        steps=trace,
        output=None,
        result=None,
        verification=result["verification"],
        claim_scope=result["claim_scope"],
        extra={"lhs": lhs, "rhs": rhs, "component_versions": list(COMPONENT_VERSIONS)},
    )
    result["trace_meta"] = trace_meta
    result["canonical_trace"] = trace_meta
    result["component_versions"] = list(COMPONENT_VERSIONS)
    return result


def maybe_extract_linear_terms(expression: str) -> dict[str, Any]:
    return extract_linear_terms(expression)


def extract_linear_terms(expression: str) -> dict[str, Any]:
    trace: list[dict[str, Any]] = []
    normalized_input = _normalize_input(expression) if isinstance(expression, str) else ""
    if not isinstance(expression, str) or not normalized_input:
        trace.append({"step": "validate_input", "status": "error", "reason": "LINEAR_EQUATION_EMPTY_INPUT"})
        return _linear_terms_error(
            expression,
            normalized_input,
            trace,
            status="invalid_input",
            code="LINEAR_EQUATION_EMPTY_INPUT",
            failed_at="validate_input",
        )
    trace.append({"step": "validate_input", "status": "ok"})

    scope_error = _check_linear_side_scope(normalized_input)
    if scope_error is not None:
        trace.append({"step": "scope_check", "status": "error", "reason": scope_error})
        return _linear_terms_error(
            expression,
            normalized_input,
            trace,
            status="unsupported_expression",
            code=scope_error,
            failed_at="scope_check",
        )
    trace.append({"step": "scope_check", "status": "ok"})

    prepared_input, preparation_steps = _prepare_linear_side_for_parser(normalized_input)
    if prepared_input != normalized_input:
        trace.append(
            {
                "step": "normalize_linear_side",
                "status": "ok",
                "before": normalized_input,
                "after": prepared_input,
                "transformations": preparation_steps,
            }
        )
    simplified_input = prepared_input
    simplifier_result = simplify_expression(prepared_input)
    simplifier_status = simplifier_result.get("status")
    if simplifier_status in {"simplified", "unchanged"} and isinstance(simplifier_result.get("after"), str):
        simplified_input = str(simplifier_result["after"])
        trace.append(
            {
                "step": "algebra_simplifier_prepass",
                "status": "ok",
                "simplifier_status": simplifier_status,
                "before": prepared_input,
                "after": simplified_input,
                "applied_rules": simplifier_result.get("applied_rules") or [],
            }
        )
    else:
        trace.append(
            {
                "step": "algebra_simplifier_prepass",
                "status": "skipped",
                "simplifier_status": simplifier_status,
                "reason": (simplifier_result.get("error") or {}).get("code")
                if isinstance(simplifier_result.get("error"), dict)
                else simplifier_result.get("stopped_reason"),
            }
        )

    try:
        tokens = _tokenize_linear_side(simplified_input)
        trace.append({"step": "tokenize_linear_side", "status": "ok", "token_count": len(tokens)})
        parser = _LinearSideParser(tokens)
        form = parser.parse()
        trace.append({"step": "parse_linear_side", "status": "ok"})
    except _LinearParseError as exc:
        trace.append({"step": "parse_linear_side", "status": "error", "reason": exc.code})
        return _linear_terms_error(
            expression,
            normalized_input,
            trace,
            status="unsupported_expression" if exc.unsupported else "invalid_input",
            code=exc.code,
            failed_at="parse_linear_side",
        )

    result = {
        "status": "extracted",
        "mode": MODE,
        "input": expression,
        "normalized_input": normalized_input,
        "prepared_input": prepared_input,
        "simplified_input": simplified_input,
        "canonical_form": _linear_form_text(form),
        "coefficient": _rational_payload(form.coefficient),
        "constant": _rational_payload(form.constant),
        "trace": trace,
        "verification": {"status": "linear_form_extracted"},
        "claim_scope": CLAIM_SCOPE_EXTRACTED,
    }
    trace_meta = build_trace_meta(
        pipeline=MODE,
        mode=MODE,
        status="success",
        user_input=expression,
        normalized_input=normalized_input,
        steps=trace,
        output=result["canonical_form"],
        result={
            "coefficient": result["coefficient"],
            "constant": result["constant"],
            "canonical_form": result["canonical_form"],
        },
        verification=result["verification"],
        claim_scope=CLAIM_SCOPE_EXTRACTED,
        extra={
            "prepared_input": prepared_input,
            "simplified_input": simplified_input,
            "component_versions": list(COMPONENT_VERSIONS),
        },
    )
    result["trace_meta"] = trace_meta
    result["canonical_trace"] = trace_meta
    result["component_versions"] = list(COMPONENT_VERSIONS)
    return result


def solve_linear_equation(expression: str) -> dict[str, Any]:
    trace: list[dict[str, Any]] = []
    detected = detect_linear_equation(expression)
    trace.extend(_prefix_trace(detected.get("trace"), "detect_linear_equation"))
    if detected.get("status") != "recognized":
        return _solver_error_from_result(expression, detected, trace)

    normalized_input = str(detected["normalized_input"])
    lhs_text = str(detected["lhs"])
    rhs_text = str(detected["rhs"])

    lhs_extracted = extract_linear_terms(lhs_text)
    trace.extend(_prefix_trace(lhs_extracted.get("trace"), "extract_lhs"))
    if lhs_extracted.get("status") != "extracted":
        return _solver_error_from_result(expression, lhs_extracted, trace, normalized_input=normalized_input, lhs=lhs_text, rhs=rhs_text)
    lhs_form = LinearForm(
        coefficient=Fraction(lhs_extracted["coefficient"]["numerator"], lhs_extracted["coefficient"]["denominator"]),
        constant=Fraction(lhs_extracted["constant"]["numerator"], lhs_extracted["constant"]["denominator"]),
    )
    lhs_prepared_text = str(lhs_extracted.get("prepared_input") or lhs_text)
    lhs_simplified_text = str(lhs_extracted.get("simplified_input") or lhs_prepared_text)

    rhs_extracted = extract_linear_terms(rhs_text)
    trace.extend(_prefix_trace(rhs_extracted.get("trace"), "extract_rhs"))
    if rhs_extracted.get("status") != "extracted":
        return _solver_error_from_result(expression, rhs_extracted, trace, normalized_input=normalized_input, lhs=lhs_text, rhs=rhs_text)
    rhs_form = LinearForm(
        coefficient=Fraction(rhs_extracted["coefficient"]["numerator"], rhs_extracted["coefficient"]["denominator"]),
        constant=Fraction(rhs_extracted["constant"]["numerator"], rhs_extracted["constant"]["denominator"]),
    )
    rhs_prepared_text = str(rhs_extracted.get("prepared_input") or rhs_text)
    rhs_simplified_text = str(rhs_extracted.get("simplified_input") or rhs_prepared_text)

    simplified_lhs = _linear_form_text(lhs_form)
    simplified_rhs = _linear_form_text(rhs_form)
    prepared_text = _equation_text(lhs_prepared_text, rhs_prepared_text)
    simplified_text = _equation_text(lhs_simplified_text, rhs_simplified_text)
    canonical_text = _equation_text(simplified_lhs, simplified_rhs)
    trace.append(
        {
            "step": "normalize_equation_sides",
            "status": "ok",
            "lhs_before": lhs_text,
            "lhs_prepared": lhs_prepared_text,
            "lhs_simplified": lhs_simplified_text,
            "lhs_after": simplified_lhs,
            "rhs_before": rhs_text,
            "rhs_prepared": rhs_prepared_text,
            "rhs_simplified": rhs_simplified_text,
            "rhs_after": simplified_rhs,
            "scope": CLAIM_SCOPE_EXTRACTED,
        }
    )

    coefficient = lhs_form.coefficient - rhs_form.coefficient
    constant = rhs_form.constant - lhs_form.constant
    trace.append(
        {
            "step": "normalize_equation",
            "status": "ok",
            "coefficient": _rational_payload(coefficient),
            "constant": _rational_payload(constant),
        }
    )

    lhs_payload = _linear_side_payload(
        lhs_text,
        lhs_form,
        prepared_text=lhs_prepared_text,
        simplified_text=lhs_simplified_text,
        canonical_text=simplified_lhs,
    )
    rhs_payload = _linear_side_payload(
        rhs_text,
        rhs_form,
        prepared_text=rhs_prepared_text,
        simplified_text=rhs_simplified_text,
        canonical_text=simplified_rhs,
    )
    normal_form = {
        "coefficient": _rational_payload(coefficient),
        "constant": _rational_payload(constant),
        "text": f"{rational_to_string(coefficient)}*x = {rational_to_string(constant)}",
    }
    proof_base = _build_linear_proof_base(
        expression=expression,
        normalized_input=normalized_input,
        prepared_text=prepared_text,
        simplified_text=simplified_text,
        lhs_text=lhs_text,
        rhs_text=rhs_text,
        lhs_form=lhs_form,
        rhs_form=rhs_form,
        normal_form_text=normal_form["text"],
    )

    if coefficient == 0:
        if constant == 0:
            trace.append({"step": "classify_solution_set", "status": "ok", "classification": "identity"})
            result = {
                "status": "infinite_solutions",
                "mode": SOLVER_MODE,
                "input": expression,
                "normalized_input": normalized_input,
                "prepared_text": prepared_text,
                "simplified_text": simplified_text,
                "canonical_text": canonical_text,
                "variable": "x",
                "lhs": lhs_payload,
                "rhs": rhs_payload,
                "normal_form": normal_form,
                "result": {
                    "type": "linear_equation_solution_set",
                    "kind": "infinite_solutions",
                    "text": "infinitely many solutions",
                },
                "verification": {"status": "identity_verified"},
                "claim_scope": CLAIM_SCOPE_SOLVED,
                "proof_steps": proof_base
                + [
                    {
                        "step": "classify_solution_set",
                        "result": "infinitely many solutions",
                        "reason": "0*x = 0",
                    }
                ],
                "trace": trace,
            }
            return _attach_solver_trace_meta(result)
        trace.append({"step": "classify_solution_set", "status": "ok", "classification": "contradiction"})
        result = {
            "status": "no_solution",
            "mode": SOLVER_MODE,
            "input": expression,
            "normalized_input": normalized_input,
            "prepared_text": prepared_text,
            "simplified_text": simplified_text,
            "canonical_text": canonical_text,
            "variable": "x",
            "lhs": lhs_payload,
            "rhs": rhs_payload,
            "normal_form": normal_form,
            "result": {
                "type": "linear_equation_solution_set",
                "kind": "no_solution",
                "text": "no solution",
            },
            "verification": {"status": "contradiction_verified"},
            "claim_scope": CLAIM_SCOPE_SOLVED,
            "proof_steps": proof_base
            + [
                {
                    "step": "classify_solution_set",
                    "result": "no solution",
                    "reason": f"0*x = {rational_to_string(constant)}",
                }
            ],
            "trace": trace,
        }
        return _attach_solver_trace_meta(result)

    solution = constant / coefficient
    trace.append({"step": "solve_for_variable", "status": "ok", "value": _rational_payload(solution)})
    lhs_value = lhs_form.coefficient * solution + lhs_form.constant
    rhs_value = rhs_form.coefficient * solution + rhs_form.constant
    verification = {
        "status": "verified_by_substitution" if lhs_value == rhs_value else "verification_failed",
        "lhs_value": _rational_payload(lhs_value),
        "rhs_value": _rational_payload(rhs_value),
    }
    trace.append({"step": "verify_by_substitution", "status": "ok" if lhs_value == rhs_value else "error", **verification})
    if lhs_value != rhs_value:
        return _solver_error(
            expression,
            normalized_input,
            trace,
            code="LINEAR_EQUATION_SOLVER_VERIFICATION_FAILED",
            failed_at="verify_by_substitution",
            lhs=lhs_text,
            rhs=rhs_text,
        )

    solution_payload = _rational_payload(solution)
    result = {
        "status": "solved",
        "mode": SOLVER_MODE,
        "input": expression,
        "normalized_input": normalized_input,
        "prepared_text": prepared_text,
        "simplified_text": simplified_text,
        "canonical_text": canonical_text,
        "variable": "x",
        "lhs": lhs_payload,
        "rhs": rhs_payload,
        "normal_form": normal_form,
        "result": {
            "type": "linear_equation_solution",
            "variable": "x",
            "value": solution_payload,
            "text": f"x = {solution_payload['text']}",
        },
        "verification": verification,
        "claim_scope": CLAIM_SCOPE_SOLVED,
        "proof_steps": proof_base
        + [
            {
                "step": "divide_by_coefficient",
                "coefficient": rational_to_string(coefficient),
                "result": f"x = {solution_payload['text']}",
            },
            {
                "step": "verify_by_substitution",
                "lhs_value": rational_to_string(lhs_value),
                "rhs_value": rational_to_string(rhs_value),
                "status": "ok",
            },
        ],
        "trace": trace,
    }
    return _attach_solver_trace_meta(result)


def _rational_payload(value: Fraction) -> dict[str, Any]:
    return {
        "type": "rational",
        "numerator": value.numerator,
        "denominator": value.denominator,
        "text": rational_to_string(value),
    }


def _linear_side_payload(
    text: str,
    form: LinearForm,
    *,
    prepared_text: str | None = None,
    simplified_text: str | None = None,
    canonical_text: str | None = None,
) -> dict[str, Any]:
    payload = {
        "text": text,
        "coefficient": _rational_payload(form.coefficient),
        "constant": _rational_payload(form.constant),
    }
    if prepared_text is not None:
        payload["prepared_text"] = prepared_text
    if simplified_text is not None:
        payload["simplified_text"] = simplified_text
    if canonical_text is not None:
        payload["canonical_text"] = canonical_text
    return payload


def _linear_form_text(form: LinearForm) -> str:
    coefficient = form.coefficient
    constant = form.constant

    if coefficient == 0:
        return rational_to_string(constant)

    if coefficient == 1:
        text = "x"
    elif coefficient == -1:
        text = "-x"
    else:
        text = f"{rational_to_string(coefficient)}*x"

    if constant == 0:
        return text
    sign = "+" if constant > 0 else "-"
    return f"{text} {sign} {rational_to_string(abs(constant))}"


def _linear_form_with_zero_coefficient_text(form: LinearForm) -> str:
    coefficient = form.coefficient
    constant = form.constant
    text = f"{rational_to_string(coefficient)}*x"
    sign = "+" if constant >= 0 else "-"
    return f"{text} {sign} {rational_to_string(abs(constant))}"


def _equation_text(lhs: str, rhs: str) -> str:
    return f"{lhs} = {rhs}"


def _build_linear_proof_base(
    *,
    expression: Any,
    normalized_input: str,
    prepared_text: str,
    simplified_text: str,
    lhs_text: str,
    rhs_text: str,
    lhs_form: LinearForm,
    rhs_form: LinearForm,
    normal_form_text: str,
) -> list[dict[str, Any]]:
    proof_steps: list[dict[str, Any]] = []
    if prepared_text.replace(" ", "") != normalized_input.replace(" ", ""):
        proof_steps.append(
            {
                "step": "prepare_input",
                "from": str(expression),
                "to": prepared_text,
                "rule": "implicit_multiplication_normalization",
            }
        )
    if simplified_text != prepared_text:
        proof_steps.append(
            {
                "step": "simplify_input",
                "from": prepared_text,
                "to": simplified_text,
                "rule": "algebra_simplifier_prepass",
            }
        )
    proof_steps.append(
        {
            "step": "extract_linear_forms",
            "lhs": lhs_text,
            "rhs": rhs_text,
            "lhs_form": _linear_form_with_zero_coefficient_text(lhs_form),
            "rhs_form": _linear_form_with_zero_coefficient_text(rhs_form),
        }
    )
    proof_steps.append({"step": "move_variable_terms", "result": normal_form_text})
    return proof_steps
