from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from math import isqrt
import re
from typing import Any

from .rational_arithmetic import rational_to_string
from .trace_logger import build_trace_meta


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

_UNSUPPORTED_FUNCTION_PATTERN = re.compile(r"\b(?:sin|cos|tan|log|sqrt)\s*\(", re.IGNORECASE)
_UNSUPPORTED_VARIABLE_PATTERN = re.compile(r"[a-wyzA-WYZ]")
_NUMBER_PATTERN = re.compile(r"(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?")


@dataclass(frozen=True)
class QuadraticForm:
    quadratic: Fraction
    linear: Fraction
    constant: Fraction


class _QuadraticParseError(ValueError):
    def __init__(self, code: str, unsupported: bool = False):
        super().__init__(ERROR_MESSAGES.get(code, code))
        self.code = code
        self.unsupported = unsupported


def solve_quadratic_equation(expression: str) -> dict[str, Any]:
    preview = preview_quadratic_equation(expression)
    result = dict(preview)
    trace = list(preview.get("trace") if isinstance(preview.get("trace"), list) else [])
    proof_steps: list[dict[str, Any]] = []
    result["mode"] = SOLVER_MODE
    result["solver_contract"] = _solver_contract_payload(active=True)

    if preview.get("status") != "recognized" or preview.get("classification") != "quadratic_candidate":
        trace.append(
            {
                "step": "activate_quadratic_solver",
                "status": "error",
                "reason": "QUADRATIC_EQUATION_NOT_QUADRATIC_CANDIDATE",
            }
        )
        proof_steps.append(
            {
                "step": "activate_quadratic_solver",
                "status": "error",
                "reason": "QUADRATIC_EQUATION_NOT_QUADRATIC_CANDIDATE",
            }
        )
        result.update(
            {
                "status": preview.get("status"),
                "result": None,
                "verification": {"status": "not_reached"},
                "claim_scope": CLAIM_SCOPE_SAFE_SHUTDOWN,
                "note": "quadratic solver requires a recognized quadratic candidate",
                "trace": trace,
                "proof_steps": proof_steps,
            }
        )
        return _attach_trace_meta(result, mode=SOLVER_MODE)

    form = _form_from_standard_payload(preview.get("standard_form"))
    discriminant = form.linear * form.linear - 4 * form.quadratic * form.constant
    proof_steps.append(
        {
            "step": "extract_quadratic_forms",
            "lhs": preview.get("lhs", {}).get("text") if isinstance(preview.get("lhs"), dict) else preview.get("lhs"),
            "rhs": preview.get("rhs", {}).get("text") if isinstance(preview.get("rhs"), dict) else preview.get("rhs"),
            "lhs_form": _quadratic_form_text(_form_from_side_payload(preview.get("lhs"))),
            "rhs_form": _quadratic_form_text(_form_from_side_payload(preview.get("rhs"))),
            "standard_form": preview.get("standard_form", {}).get("text") if isinstance(preview.get("standard_form"), dict) else None,
        }
    )
    trace.append({"step": "activate_quadratic_solver", "status": "ok", "scope": "rational_roots_only"})
    trace.append(
        {
            "step": "classify_real_solution_set",
            "status": "ok",
            "discriminant": rational_to_string(discriminant),
            "classification": _discriminant_classification(discriminant),
        }
    )
    proof_steps.append(
        {
            "step": "classify_real_solution_set",
            "discriminant": _rational_payload(discriminant),
            "classification": _discriminant_classification(discriminant),
        }
    )
    if discriminant < 0:
        trace.append(
            {
                "step": "derive_candidate_roots",
                "status": "unsupported",
                "reason": "negative_discriminant_outside_rational_root_mvp",
            }
        )
        proof_steps.append(
            {
                "step": "derive_candidate_roots",
                "status": "unsupported",
                "reason": "negative_discriminant_outside_rational_root_mvp",
            }
        )
        result.update(
            _solver_not_solved_update(
                trace,
                "negative discriminant is outside the rational-root solver MVP",
                proof_steps=proof_steps,
            )
        )
        return _attach_trace_meta(result, mode=SOLVER_MODE)

    sqrt_discriminant = _sqrt_fraction_if_rational(discriminant)
    if sqrt_discriminant is None:
        trace.append(
            {
                "step": "derive_candidate_roots",
                "status": "unsupported",
                "reason": "irrational_roots_outside_mvp",
            }
        )
        proof_steps.append(
            {
                "step": "derive_candidate_roots",
                "status": "unsupported",
                "reason": "irrational_roots_outside_mvp",
            }
        )
        result.update(
            _solver_not_solved_update(
                trace,
                "irrational roots are outside the rational-root solver MVP",
                proof_steps=proof_steps,
            )
        )
        return _attach_trace_meta(result, mode=SOLVER_MODE)

    denominator = 2 * form.quadratic
    candidates = [(-form.linear - sqrt_discriminant) / denominator]
    if sqrt_discriminant != 0:
        candidates.append((-form.linear + sqrt_discriminant) / denominator)
    candidates = _unique_sorted_fractions(candidates)
    trace.append(
        {
            "step": "derive_candidate_roots",
            "status": "ok",
            "candidate_roots": [rational_to_string(candidate) for candidate in candidates],
            "formula": "(-b ± sqrt(D)) / (2*a)",
        }
    )
    proof_steps.append(
        {
            "step": "derive_candidate_roots",
            "formula": "(-b ± sqrt(D)) / (2*a)",
            "discriminant": _rational_payload(discriminant),
            "candidate_roots": [_rational_payload(candidate) for candidate in candidates],
        }
    )
    verification_steps = [_verify_root_payload(form, candidate) for candidate in candidates]
    verification_ok = all(step["status"] == "ok" for step in verification_steps)
    trace.append(
        {
            "step": "verify_by_substitution",
            "status": "ok" if verification_ok else "error",
            "checks": verification_steps,
        }
    )
    proof_steps.append(
        {
            "step": "verify_by_substitution",
            "checks": verification_steps,
            "status": "ok" if verification_ok else "error",
        }
    )
    if not verification_ok:
        trace.append(
            {
                "step": "emit_solution_claim",
                "status": "blocked",
                "reason": "substitution_verification_failed",
            }
        )
        proof_steps.append(
            {
                "step": "emit_solution_claim",
                "status": "blocked",
                "reason": "substitution_verification_failed",
            }
        )
        result.update(
            _solver_not_solved_update(
                trace,
                "candidate roots failed substitution verification",
                proof_steps=proof_steps,
            )
        )
        return _attach_trace_meta(result, mode=SOLVER_MODE)

    solution_set = "one_repeated_real_root" if len(candidates) == 1 else "two_real_roots"
    solver_result = {
        "type": "quadratic_equation_solution_set",
        "variable": "x",
        "solution_set": solution_set,
        "values": [_rational_payload(candidate) for candidate in candidates],
        "text": _solution_set_text(candidates),
    }
    trace.append({"step": "emit_solution_claim", "status": "ok", "solution_set": solution_set})
    proof_steps.append(
        {
            "step": "emit_solution_claim",
            "solution_set": solution_set,
            "result": solver_result["text"],
        }
    )
    result.update(
        {
            "status": "solved",
            "result": solver_result,
            "verification": {"status": "verified_by_substitution", "checks": verification_steps},
            "claim_scope": CLAIM_SCOPE_SOLVER,
            "proof_steps": proof_steps,
            "note": "quadratic equation solved for exact rational roots only",
            "trace": trace,
        }
    )
    return _attach_trace_meta(result, mode=SOLVER_MODE)


def preview_quadratic_equation(expression: str) -> dict[str, Any]:
    trace: list[dict[str, Any]] = []
    normalized_input = _normalize_input(expression) if isinstance(expression, str) else ""

    if not isinstance(expression, str) or not normalized_input:
        trace.append({"step": "validate_input", "status": "error", "reason": "QUADRATIC_EQUATION_EMPTY_INPUT"})
        return _error_result(expression, normalized_input, trace, status="invalid_input", code="QUADRATIC_EQUATION_EMPTY_INPUT", failed_at="validate_input")
    trace.append({"step": "validate_input", "status": "ok"})

    equals_count = normalized_input.count("=")
    if equals_count == 0:
        trace.append({"step": "split_equation", "status": "error", "reason": "QUADRATIC_EQUATION_MISSING_EQUALS"})
        return _error_result(expression, normalized_input, trace, status="invalid_input", code="QUADRATIC_EQUATION_MISSING_EQUALS", failed_at="split_equation")
    if equals_count > 1:
        trace.append({"step": "split_equation", "status": "error", "reason": "QUADRATIC_EQUATION_MULTIPLE_EQUALS"})
        return _error_result(expression, normalized_input, trace, status="invalid_input", code="QUADRATIC_EQUATION_MULTIPLE_EQUALS", failed_at="split_equation")

    lhs_text, rhs_text = _split_normalized_equation(normalized_input)
    if not lhs_text or not rhs_text:
        trace.append({"step": "split_equation", "status": "error", "reason": "QUADRATIC_EQUATION_EMPTY_SIDE"})
        return _error_result(
            expression,
            normalized_input,
            trace,
            status="invalid_input",
            code="QUADRATIC_EQUATION_EMPTY_SIDE",
            failed_at="split_equation",
            lhs=lhs_text,
            rhs=rhs_text,
        )
    trace.append({"step": "split_equation", "status": "ok"})

    scope_error = _check_scope(normalized_input)
    if scope_error is not None:
        trace.append({"step": "scope_check", "status": "error", "reason": scope_error})
        return _error_result(
            expression,
            normalized_input,
            trace,
            status="unsupported_expression" if scope_error != "QUADRATIC_EQUATION_MISSING_VARIABLE" else "invalid_input",
            code=scope_error,
            failed_at="scope_check",
            lhs=lhs_text,
            rhs=rhs_text,
        )
    trace.append({"step": "scope_check", "status": "ok"})

    lhs_extracted = _extract_quadratic_side(lhs_text)
    trace.extend(_prefix_trace(lhs_extracted["trace"], "extract_lhs"))
    if lhs_extracted["status"] != "extracted":
        return _error_result_from_extraction(expression, normalized_input, trace, lhs_extracted, lhs_text, rhs_text)
    rhs_extracted = _extract_quadratic_side(rhs_text)
    trace.extend(_prefix_trace(rhs_extracted["trace"], "extract_rhs"))
    if rhs_extracted["status"] != "extracted":
        return _error_result_from_extraction(expression, normalized_input, trace, rhs_extracted, lhs_text, rhs_text)

    lhs_form = lhs_extracted["form"]
    rhs_form = rhs_extracted["form"]
    standard_form = QuadraticForm(
        quadratic=lhs_form.quadratic - rhs_form.quadratic,
        linear=lhs_form.linear - rhs_form.linear,
        constant=lhs_form.constant - rhs_form.constant,
    )
    degree = _degree(standard_form)
    classification = "quadratic_candidate" if degree == 2 else "not_quadratic"
    discriminant = _discriminant_payload(standard_form) if degree == 2 else None
    trace.append(
        {
            "step": "classify_polynomial_degree",
            "status": "ok",
            "degree": degree,
            "classification": classification,
        }
    )
    if discriminant is not None:
        trace.append(
            {
                "step": "preview_discriminant",
                "status": "ok",
                "formula": "b^2 - 4*a*c",
                "value": discriminant["value"],
                "classification": discriminant["classification"],
            }
        )

    result = {
        "status": "recognized" if classification == "quadratic_candidate" else "not_quadratic",
        "mode": MODE,
        "input": expression,
        "normalized_input": normalized_input,
        "prepared_text": f"{lhs_extracted['prepared_input']} = {rhs_extracted['prepared_input']}",
        "canonical_text": f"{_quadratic_form_text(lhs_form)} = {_quadratic_form_text(rhs_form)}",
        "lhs": _side_payload(lhs_text, lhs_extracted),
        "rhs": _side_payload(rhs_text, rhs_extracted),
        "variable": "x",
        "degree": degree,
        "classification": classification,
        "standard_form": _standard_form_payload(standard_form),
        "discriminant_preview": discriminant,
        "solver_contract": _solver_contract_payload(active=False),
        "result": None,
        "verification": {"status": "preview_not_solved"},
        "claim_scope": CLAIM_SCOPE_PREVIEW,
        "note": "quadratic equation preview only; solving is not implemented",
        "trace": trace,
    }
    return _attach_trace_meta(result, mode=MODE)


def _extract_quadratic_side(expression: str) -> dict[str, Any]:
    trace: list[dict[str, Any]] = []
    normalized_input = _normalize_input(expression)
    trace.append({"step": "validate_input", "status": "ok"})
    prepared_input, transformations = _prepare_quadratic_side_for_parser(normalized_input)
    if prepared_input != normalized_input.replace(" ", ""):
        trace.append(
            {
                "step": "normalize_quadratic_side",
                "status": "ok",
                "before": normalized_input,
                "after": prepared_input,
                "transformations": transformations,
            }
        )
    try:
        tokens = _tokenize_quadratic_side(prepared_input)
        trace.append({"step": "tokenize_quadratic_side", "status": "ok", "token_count": len(tokens)})
        parser = _QuadraticSideParser(tokens)
        form = parser.parse()
        trace.append({"step": "parse_quadratic_side", "status": "ok"})
    except _QuadraticParseError as exc:
        trace.append({"step": "parse_quadratic_side", "status": "error", "reason": exc.code})
        return {
            "status": "unsupported_expression" if exc.unsupported else "invalid_input",
            "prepared_input": prepared_input,
            "trace": trace,
            "error": {"code": exc.code, "message": ERROR_MESSAGES.get(exc.code, exc.code)},
        }
    return {
        "status": "extracted",
        "prepared_input": prepared_input,
        "canonical_form": _quadratic_form_text(form),
        "form": form,
        "trace": trace,
    }


class _QuadraticSideParser:
    def __init__(self, tokens: list[str]) -> None:
        self.tokens = tokens
        self.pos = 0

    def parse(self) -> QuadraticForm:
        form = self._parse_expression()
        if self.pos != len(self.tokens):
            raise _QuadraticParseError("QUADRATIC_EQUATION_PARSE_ERROR")
        return form

    def _parse_expression(self) -> QuadraticForm:
        form = self._parse_term()
        while self._peek() in {"+", "-"}:
            op = self._consume()
            right = self._parse_term()
            form = _add_forms(form, right) if op == "+" else _sub_forms(form, right)
        return form

    def _parse_term(self) -> QuadraticForm:
        form = self._parse_power()
        while self._peek() in {"*", "/"}:
            op = self._consume()
            right = self._parse_power()
            form = _mul_forms(form, right) if op == "*" else _div_forms(form, right)
        return form

    def _parse_power(self) -> QuadraticForm:
        base = self._parse_factor()
        if self._peek() not in {"^", "**"}:
            return base
        self._consume()
        exponent = self._parse_factor()
        if exponent.quadratic != 0 or exponent.linear != 0 or exponent.constant != 2:
            raise _QuadraticParseError("QUADRATIC_EQUATION_UNSUPPORTED_POWER", unsupported=True)
        if base.quadratic != 0:
            raise _QuadraticParseError("QUADRATIC_EQUATION_UNSUPPORTED_DEGREE", unsupported=True)
        if base.linear == 0 and base.constant != 0:
            return QuadraticForm(Fraction(0), Fraction(0), base.constant * base.constant)
        if base.linear != 1 or base.constant != 0:
            raise _QuadraticParseError("QUADRATIC_EQUATION_UNSUPPORTED_POWER", unsupported=True)
        return QuadraticForm(Fraction(1), Fraction(0), Fraction(0))

    def _parse_factor(self) -> QuadraticForm:
        token = self._peek()
        if token in {"+", "-"}:
            op = self._consume()
            form = self._parse_factor()
            return form if op == "+" else _neg_form(form)
        if token == "(":
            self._consume()
            form = self._parse_expression()
            if self._peek() != ")":
                raise _QuadraticParseError("QUADRATIC_EQUATION_PARSE_ERROR")
            self._consume()
            return form
        if token == "x":
            self._consume()
            return QuadraticForm(Fraction(0), Fraction(1), Fraction(0))
        if token is not None and _NUMBER_PATTERN.fullmatch(token):
            self._consume()
            return QuadraticForm(Fraction(0), Fraction(0), Fraction(token))
        raise _QuadraticParseError("QUADRATIC_EQUATION_PARSE_ERROR")

    def _peek(self) -> str | None:
        if self.pos >= len(self.tokens):
            return None
        return self.tokens[self.pos]

    def _consume(self) -> str:
        token = self.tokens[self.pos]
        self.pos += 1
        return token


def _tokenize_quadratic_side(expression: str) -> list[str]:
    tokens: list[str] = []
    pos = 0
    while pos < len(expression):
        ch = expression[pos]
        if expression.startswith("**", pos):
            tokens.append("**")
            pos += 2
            continue
        if ch in "+-*/()^":
            tokens.append(ch)
            pos += 1
            continue
        if ch == "x":
            tokens.append(ch)
            pos += 1
            continue
        match = _NUMBER_PATTERN.match(expression, pos)
        if match:
            tokens.append(match.group(0))
            pos = match.end()
            continue
        raise _QuadraticParseError("QUADRATIC_EQUATION_UNSUPPORTED_TOKEN", unsupported=True)
    return tokens


def _prepare_quadratic_side_for_parser(expression: str) -> tuple[str, list[str]]:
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


def _add_forms(a: QuadraticForm, b: QuadraticForm) -> QuadraticForm:
    return QuadraticForm(a.quadratic + b.quadratic, a.linear + b.linear, a.constant + b.constant)


def _sub_forms(a: QuadraticForm, b: QuadraticForm) -> QuadraticForm:
    return QuadraticForm(a.quadratic - b.quadratic, a.linear - b.linear, a.constant - b.constant)


def _neg_form(form: QuadraticForm) -> QuadraticForm:
    return QuadraticForm(-form.quadratic, -form.linear, -form.constant)


def _mul_forms(a: QuadraticForm, b: QuadraticForm) -> QuadraticForm:
    if _degree(a) > 0 and _degree(b) > 0:
        raise _QuadraticParseError("QUADRATIC_EQUATION_UNSUPPORTED_DEGREE", unsupported=True)
    values = [a.constant, a.linear, a.quadratic]
    other = [b.constant, b.linear, b.quadratic]
    coeffs = [Fraction(0), Fraction(0), Fraction(0), Fraction(0), Fraction(0)]
    for i, left in enumerate(values):
        for j, right in enumerate(other):
            coeffs[i + j] += left * right
    if coeffs[3] != 0 or coeffs[4] != 0:
        raise _QuadraticParseError("QUADRATIC_EQUATION_UNSUPPORTED_DEGREE", unsupported=True)
    return QuadraticForm(coeffs[2], coeffs[1], coeffs[0])


def _div_forms(a: QuadraticForm, b: QuadraticForm) -> QuadraticForm:
    if b.quadratic != 0 or b.linear != 0:
        raise _QuadraticParseError("QUADRATIC_EQUATION_UNSUPPORTED_DIVISION_BY_VARIABLE", unsupported=True)
    if b.constant == 0:
        raise _QuadraticParseError("QUADRATIC_EQUATION_DIVISION_BY_ZERO")
    return QuadraticForm(a.quadratic / b.constant, a.linear / b.constant, a.constant / b.constant)


def _degree(form: QuadraticForm) -> int:
    if form.quadratic != 0:
        return 2
    if form.linear != 0:
        return 1
    return 0


def _quadratic_form_text(form: QuadraticForm) -> str:
    parts: list[tuple[Fraction, str]] = [
        (form.quadratic, "x^2"),
        (form.linear, "x"),
        (form.constant, ""),
    ]
    rendered: list[str] = []
    for coefficient, suffix in parts:
        if coefficient == 0:
            continue
        text = _term_text(coefficient, suffix)
        if not rendered:
            rendered.append(text)
        elif coefficient > 0:
            rendered.append(f"+ {text}")
        else:
            rendered.append(f"- {_term_text(abs(coefficient), suffix)}")
    return " ".join(rendered) if rendered else "0"


def _term_text(coefficient: Fraction, suffix: str) -> str:
    if not suffix:
        return rational_to_string(coefficient)
    if coefficient == 1:
        return suffix
    if coefficient == -1:
        return f"-{suffix}"
    return f"{rational_to_string(coefficient)}*{suffix}"


def _standard_form_payload(form: QuadraticForm) -> dict[str, Any]:
    return {
        "a": _rational_payload(form.quadratic),
        "b": _rational_payload(form.linear),
        "c": _rational_payload(form.constant),
        "text": f"{_quadratic_form_text(form)} = 0",
    }


def _discriminant_payload(form: QuadraticForm) -> dict[str, Any]:
    value = form.linear * form.linear - 4 * form.quadratic * form.constant
    if value > 0:
        classification = "positive"
    elif value == 0:
        classification = "zero"
    else:
        classification = "negative"
    return {
        "formula": "b^2 - 4*a*c",
        "value": _rational_payload(value),
        "classification": classification,
        "note": "discriminant preview only; roots are not computed",
    }


def _solver_contract_payload(*, active: bool) -> dict[str, Any]:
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


def _form_from_side_payload(payload: Any) -> QuadraticForm:
    if not isinstance(payload, dict):
        return QuadraticForm(Fraction(0), Fraction(0), Fraction(0))
    quadratic = _fraction_from_rational_payload(payload.get("quadratic"))
    linear = _fraction_from_rational_payload(payload.get("linear"))
    constant = _fraction_from_rational_payload(payload.get("constant"))
    return QuadraticForm(quadratic, linear, constant)


def _form_from_standard_payload(payload: Any) -> QuadraticForm:
    if not isinstance(payload, dict):
        return QuadraticForm(Fraction(0), Fraction(0), Fraction(0))
    return QuadraticForm(
        _fraction_from_rational_payload(payload.get("a")),
        _fraction_from_rational_payload(payload.get("b")),
        _fraction_from_rational_payload(payload.get("c")),
    )


def _fraction_from_rational_payload(payload: Any) -> Fraction:
    if not isinstance(payload, dict):
        return Fraction(0)
    numerator = payload.get("numerator")
    denominator = payload.get("denominator")
    if not isinstance(numerator, int) or not isinstance(denominator, int) or denominator == 0:
        return Fraction(0)
    return Fraction(numerator, denominator)


def _discriminant_classification(value: Fraction) -> str:
    if value > 0:
        return "positive"
    if value == 0:
        return "zero"
    return "negative"


def _sqrt_fraction_if_rational(value: Fraction) -> Fraction | None:
    if value < 0:
        return None
    numerator_root = isqrt(value.numerator)
    denominator_root = isqrt(value.denominator)
    if numerator_root * numerator_root != value.numerator:
        return None
    if denominator_root * denominator_root != value.denominator:
        return None
    return Fraction(numerator_root, denominator_root)


def _unique_sorted_fractions(values: list[Fraction]) -> list[Fraction]:
    return sorted(set(values))


def _verify_root_payload(form: QuadraticForm, root: Fraction) -> dict[str, Any]:
    value = form.quadratic * root * root + form.linear * root + form.constant
    return {
        "root": _rational_payload(root),
        "substitution_value": _rational_payload(value),
        "status": "ok" if value == 0 else "error",
    }


def _solution_set_text(values: list[Fraction]) -> str:
    rendered = ", ".join(f"x = {rational_to_string(value)}" for value in values)
    return rendered if rendered else "no rational roots"


def _solver_not_solved_update(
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


def _side_payload(text: str, extracted: dict[str, Any]) -> dict[str, Any]:
    form = extracted["form"]
    return {
        "text": text,
        "prepared_text": extracted["prepared_input"],
        "canonical_text": extracted["canonical_form"],
        "quadratic": _rational_payload(form.quadratic),
        "linear": _rational_payload(form.linear),
        "constant": _rational_payload(form.constant),
    }


def _rational_payload(value: Fraction) -> dict[str, Any]:
    return {
        "type": "rational",
        "numerator": value.numerator,
        "denominator": value.denominator,
        "text": rational_to_string(value),
    }


def _check_scope(normalized_input: str) -> str | None:
    if _UNSUPPORTED_FUNCTION_PATTERN.search(normalized_input):
        return "QUADRATIC_EQUATION_UNSUPPORTED_FUNCTION"
    if "x" not in normalized_input:
        if _UNSUPPORTED_VARIABLE_PATTERN.search(normalized_input):
            return "QUADRATIC_EQUATION_UNSUPPORTED_VARIABLE"
        return "QUADRATIC_EQUATION_MISSING_VARIABLE"
    if _UNSUPPORTED_VARIABLE_PATTERN.search(normalized_input):
        return "QUADRATIC_EQUATION_UNSUPPORTED_VARIABLE"
    return None


def _normalize_input(expression: str) -> str:
    normalized = expression.strip().lower()
    normalized = re.sub(r"(?<=\d),(?=\d)", ".", normalized)
    normalized = re.sub(r"\s+", " ", normalized)
    return normalized


def _split_normalized_equation(normalized_input: str) -> tuple[str, str]:
    lhs, rhs = normalized_input.split("=", 1)
    return lhs.strip(), rhs.strip()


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


def _attach_trace_meta(result: dict[str, Any], *, mode: str) -> dict[str, Any]:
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


def _error_result_from_extraction(
    input_text: Any,
    normalized_input: str,
    trace: list[dict[str, Any]],
    extraction: dict[str, Any],
    lhs: str,
    rhs: str,
) -> dict[str, Any]:
    error = extraction.get("error") if isinstance(extraction.get("error"), dict) else {}
    code = str(error.get("code") or "QUADRATIC_EQUATION_PARSE_ERROR")
    return _error_result(
        input_text,
        normalized_input,
        trace,
        status=str(extraction.get("status") or "invalid_input"),
        code=code,
        failed_at="parse_quadratic_side",
        lhs=lhs,
        rhs=rhs,
    )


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
        "solver_contract": _solver_contract_payload(active=False),
        "result": None,
        "trace": trace,
        "trace_meta": trace_meta,
        "canonical_trace": trace_meta,
        "verification": {"status": "not_reached"},
        "claim_scope": CLAIM_SCOPE_SAFE_SHUTDOWN,
        "error": {"code": code, "message": message},
    }
