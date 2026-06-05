from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
import re
from typing import Any

from .algebra_simplifier import simplify_expression
from .rational_arithmetic import rational_to_string
from .trace_logger import build_trace_meta


MODE = "linear_equation_mvp"
SOLVER_MODE = "linear_equation_solver_mvp"
CLAIM_SCOPE_RECOGNIZED = "linear_equation_recognition_mvp"
CLAIM_SCOPE_EXTRACTED = "linear_form_extraction_mvp"
CLAIM_SCOPE_SOLVED = "linear_equation_solver_mvp"
CLAIM_SCOPE_SAFE_SHUTDOWN = "no_claim_safe_shutdown"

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

_UNSUPPORTED_FUNCTION_PATTERN = re.compile(r"\b(?:sin|cos|tan|log|sqrt)\s*\(", re.IGNORECASE)
_UNSUPPORTED_VARIABLE_PATTERN = re.compile(r"[a-wyzA-WYZ]")
_NUMBER_PATTERN = re.compile(r"(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?")


@dataclass(frozen=True)
class LinearForm:
    coefficient: Fraction
    constant: Fraction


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
    return {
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

    return {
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


class _LinearParseError(ValueError):
    def __init__(self, code: str, unsupported: bool = False):
        super().__init__(ERROR_MESSAGES.get(code, code))
        self.code = code
        self.unsupported = unsupported


class _LinearSideParser:
    def __init__(self, tokens: list[str]) -> None:
        self.tokens = tokens
        self.pos = 0

    def parse(self) -> LinearForm:
        if not self.tokens:
            raise _LinearParseError("LINEAR_EQUATION_PARSE_ERROR")
        form = self._parse_expression()
        if self.pos != len(self.tokens):
            raise _LinearParseError("LINEAR_EQUATION_PARSE_ERROR")
        return form

    def _parse_expression(self) -> LinearForm:
        form = self._parse_term()
        while self._peek() in {"+", "-"}:
            op = self._consume()
            right = self._parse_term()
            form = _add_forms(form, right) if op == "+" else _sub_forms(form, right)
        return form

    def _parse_term(self) -> LinearForm:
        form = self._parse_factor()
        while self._peek() in {"*", "/"}:
            op = self._consume()
            right = self._parse_factor()
            if op == "*":
                form = _mul_forms(form, right)
            else:
                form = _div_forms(form, right)
        return form

    def _parse_factor(self) -> LinearForm:
        token = self._peek()
        if token in {"+", "-"}:
            op = self._consume()
            form = self._parse_factor()
            return form if op == "+" else _neg_form(form)
        if token == "(":
            self._consume()
            form = self._parse_expression()
            if self._peek() != ")":
                raise _LinearParseError("LINEAR_EQUATION_PARSE_ERROR")
            self._consume()
            return form
        if token == "x":
            self._consume()
            return LinearForm(Fraction(1), Fraction(0))
        if token is not None and _NUMBER_PATTERN.fullmatch(token):
            self._consume()
            return LinearForm(Fraction(0), Fraction(token))
        raise _LinearParseError("LINEAR_EQUATION_PARSE_ERROR")

    def _peek(self) -> str | None:
        if self.pos >= len(self.tokens):
            return None
        return self.tokens[self.pos]

    def _consume(self) -> str:
        token = self.tokens[self.pos]
        self.pos += 1
        return token


def _tokenize_linear_side(expression: str) -> list[str]:
    compact = expression.replace(" ", "")
    tokens: list[str] = []
    pos = 0
    while pos < len(compact):
        ch = compact[pos]
        if ch in "+-*/()":
            tokens.append(ch)
            pos += 1
            continue
        if ch == "x":
            tokens.append(ch)
            pos += 1
            continue
        match = _NUMBER_PATTERN.match(compact, pos)
        if match:
            tokens.append(match.group(0))
            pos = match.end()
            continue
        raise _LinearParseError("LINEAR_EQUATION_UNSUPPORTED_TOKEN", unsupported=True)
    return tokens


def _prepare_linear_side_for_parser(expression: str) -> tuple[str, list[str]]:
    prepared = expression.replace(" ", "")
    steps: list[str] = []

    with_number_variable = re.sub(rf"({_NUMBER_PATTERN.pattern})(?=x\b)", r"\1*", prepared)
    if with_number_variable != prepared:
        steps.append("implicit_number_variable_multiplication")
        prepared = with_number_variable

    with_number_parenthesis = re.sub(rf"({_NUMBER_PATTERN.pattern})(?=\()", r"\1*", prepared)
    if with_number_parenthesis != prepared:
        steps.append("implicit_number_parenthesis_multiplication")
        prepared = with_number_parenthesis

    with_parenthesis_next = re.sub(r"\)(?=(?:x\b|\d|\.|\())", ")*", prepared)
    if with_parenthesis_next != prepared:
        steps.append("implicit_parenthesis_multiplication")
        prepared = with_parenthesis_next

    with_variable_parenthesis = re.sub(r"\bx(?=\()", "x*", prepared)
    if with_variable_parenthesis != prepared:
        steps.append("implicit_variable_parenthesis_multiplication")
        prepared = with_variable_parenthesis

    return prepared, steps


def _add_forms(a: LinearForm, b: LinearForm) -> LinearForm:
    return LinearForm(a.coefficient + b.coefficient, a.constant + b.constant)


def _sub_forms(a: LinearForm, b: LinearForm) -> LinearForm:
    return LinearForm(a.coefficient - b.coefficient, a.constant - b.constant)


def _neg_form(form: LinearForm) -> LinearForm:
    return LinearForm(-form.coefficient, -form.constant)


def _mul_forms(a: LinearForm, b: LinearForm) -> LinearForm:
    if a.coefficient != 0 and b.coefficient != 0:
        raise _LinearParseError("LINEAR_EQUATION_UNSUPPORTED_NONLINEAR_MULTIPLICATION", unsupported=True)
    if a.coefficient == 0:
        return LinearForm(b.coefficient * a.constant, b.constant * a.constant)
    return LinearForm(a.coefficient * b.constant, a.constant * b.constant)


def _div_forms(a: LinearForm, b: LinearForm) -> LinearForm:
    if b.coefficient != 0:
        raise _LinearParseError("LINEAR_EQUATION_UNSUPPORTED_DIVISION_BY_VARIABLE", unsupported=True)
    if b.constant == 0:
        raise _LinearParseError("LINEAR_EQUATION_DIVISION_BY_ZERO")
    return LinearForm(a.coefficient / b.constant, a.constant / b.constant)


def _normalize_input(expression: str) -> str:
    normalized = expression.strip().lower()
    normalized = re.sub(r"(?<=\d),(?=\d)", ".", normalized)
    normalized = re.sub(r"\s+", " ", normalized)
    return normalized


def _split_normalized_equation(normalized_input: str) -> tuple[str, str]:
    lhs, rhs = normalized_input.split("=", 1)
    return lhs.strip(), rhs.strip()


def _check_variable_scope(normalized_input: str) -> str | None:
    if "x" not in normalized_input:
        if _UNSUPPORTED_VARIABLE_PATTERN.search(normalized_input):
            return "LINEAR_EQUATION_UNSUPPORTED_VARIABLE"
        return "LINEAR_EQUATION_MISSING_VARIABLE"
    if _UNSUPPORTED_VARIABLE_PATTERN.search(normalized_input):
        return "LINEAR_EQUATION_UNSUPPORTED_VARIABLE"
    return None


def _check_unsupported_scope(normalized_input: str) -> str | None:
    function_error = _check_unsupported_function(normalized_input)
    if function_error is not None:
        return function_error
    if "^" in normalized_input or "**" in normalized_input:
        return "LINEAR_EQUATION_UNSUPPORTED_POWER"
    compact = normalized_input.replace(" ", "")
    if re.search(r"x\s*\*\s*x", normalized_input) or "x*x" in compact:
        return "LINEAR_EQUATION_UNSUPPORTED_NONLINEAR_TERM"
    if re.search(r"\bx{2,}\b", compact):
        return "LINEAR_EQUATION_UNSUPPORTED_NONLINEAR_TERM"
    return None


def _check_unsupported_function(normalized_input: str) -> str | None:
    if _UNSUPPORTED_FUNCTION_PATTERN.search(normalized_input):
        return "LINEAR_EQUATION_UNSUPPORTED_FUNCTION"
    return None


def _check_linear_side_scope(normalized_input: str) -> str | None:
    function_error = _check_unsupported_function(normalized_input)
    if function_error is not None:
        return function_error
    if _UNSUPPORTED_VARIABLE_PATTERN.search(normalized_input):
        return "LINEAR_EQUATION_UNSUPPORTED_VARIABLE"
    if "^" in normalized_input or "**" in normalized_input:
        return "LINEAR_EQUATION_UNSUPPORTED_POWER"
    compact = normalized_input.replace(" ", "")
    if "x*x" in compact:
        return "LINEAR_EQUATION_UNSUPPORTED_NONLINEAR_TERM"
    return None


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


def _prefix_trace(raw_trace: Any, prefix: str) -> list[dict[str, Any]]:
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


def _attach_solver_trace_meta(result: dict[str, Any]) -> dict[str, Any]:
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
        },
    )
    result["trace_meta"] = trace_meta
    result["canonical_trace"] = trace_meta
    return result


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


def _solver_error_from_result(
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
    return _solver_error(
        input_text,
        normalized_input or str(result.get("normalized_input") or ""),
        trace,
        code=code,
        failed_at="solve_linear_equation",
        status=str(result.get("status") or "invalid_input"),
        lhs=lhs or (result_lhs if isinstance(result_lhs, str) else None),
        rhs=rhs or (result_rhs if isinstance(result_rhs, str) else None),
    )


def _solver_error(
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
        extra={"lhs": lhs, "rhs": rhs, "variable": "x" if "x" in normalized_input else None},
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
        "verification": {"status": "not_reached"},
        "claim_scope": CLAIM_SCOPE_SAFE_SHUTDOWN,
        "error": {"code": code, "message": message},
    }


def _linear_terms_error(
    input_text: Any,
    normalized_input: str,
    trace: list[dict[str, Any]],
    *,
    status: str,
    code: str,
    failed_at: str,
) -> dict[str, Any]:
    message = ERROR_MESSAGES.get(code, code)
    return {
        "status": status,
        "mode": MODE,
        "input": input_text,
        "normalized_input": normalized_input,
        "coefficient": None,
        "constant": None,
        "trace": trace,
        "verification": {"status": "not_reached"},
        "claim_scope": CLAIM_SCOPE_SAFE_SHUTDOWN,
        "error": {"code": code, "message": message},
        "trace_meta": build_trace_meta(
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
        ),
    }


def _error_result(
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
        extra={"lhs": lhs, "rhs": rhs, "variable": None},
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
        "verification": {"status": "not_reached"},
        "claim_scope": CLAIM_SCOPE_SAFE_SHUTDOWN,
        "error": {
            "code": code,
            "message": message,
        },
    }
