from __future__ import annotations

import re
from fractions import Fraction
from typing import Any

from .calculator import EXPR_NUMBER_PATTERN
from .trace_schema import build_trace_meta


MODE = "rational_arithmetic"
CLAIM_SCOPE_SOLVED = "exact_rational_arithmetic_mvp"
CLAIM_SCOPE_SAFE_SHUTDOWN = "no_claim_safe_shutdown"

MAX_POWER_ABS_EXPONENT = 64
MAX_ROOT_DEGREE = 12
MAX_RATIONAL_BITS = 4096

_SUPPORTED_FUNCTIONS = {"sqrt", "root"}
_NUMBER_RE = re.compile(EXPR_NUMBER_PATTERN)
_IDENTIFIER_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
_PRECEDENCE = {
    "+": 1,
    "-": 1,
    "*": 2,
    "/": 2,
    "^": 3,
    "u+": 4,
    "u-": 4,
}
_RIGHT_ASSOCIATIVE = {"^", "u+", "u-"}

_COMPONENT_VERSIONS = [
    {"component_id": "rational_arithmetic_mvp", "version": "v2"},
    {"component_id": "rational_power_eval", "version": "v1"},
    {"component_id": "rational_root_eval", "version": "v1"},
]


class _RationalParseError(ValueError):
    def __init__(self, code: str, message: str, status: str = "invalid_input") -> None:
        super().__init__(message)
        self.code = code
        self.status = status


class _RationalEvaluationError(ValueError):
    def __init__(self, code: str, message: str, status: str = "unsupported_expression") -> None:
        super().__init__(message)
        self.code = code
        self.status = status


def parse_rational_value(value: str) -> Fraction:
    text = str(value).strip()
    if not text:
        raise ValueError("EMPTY_VALUE")
    if not re.fullmatch(EXPR_NUMBER_PATTERN, text):
        raise ValueError("INVALID_RATIONAL_VALUE")
    return Fraction(text)


def rational_to_string(value: Fraction) -> str:
    if value.denominator == 1:
        return str(value.numerator)
    return f"{value.numerator}/{value.denominator}"


def evaluate_rational_expression(expression: str) -> dict[str, Any]:
    trace: list[dict[str, Any]] = []
    input_text = expression
    normalized_input = expression.strip() if isinstance(expression, str) else ""

    if not isinstance(expression, str) or not normalized_input:
        trace.append({"step": "input_validation", "status": "error", "reason": "EMPTY_EXPRESSION"})
        return _error_result(
            input_text,
            normalized_input,
            trace,
            status="invalid_input",
            code="EMPTY_EXPRESSION",
            message="Expression is empty.",
            failed_at="input_validation",
        )

    try:
        tokens = _tokenize_rational_expression(normalized_input)
        trace.append({"step": "tokenize", "status": "ok", "token_count": len(tokens)})
    except _RationalParseError as exc:
        trace.append({"step": "tokenize", "status": "error", "reason": exc.code})
        return _error_result(
            input_text,
            normalized_input,
            trace,
            status=exc.status,
            code=exc.code,
            message=str(exc),
            failed_at="tokenize",
        )

    try:
        rpn = _to_rpn(tokens)
        trace.append({"step": "to_rpn", "status": "ok", "token_count": len(rpn)})
    except _RationalParseError as exc:
        trace.append({"step": "to_rpn", "status": "error", "reason": exc.code})
        return _error_result(
            input_text,
            normalized_input,
            trace,
            status=exc.status,
            code=exc.code,
            message=str(exc),
            failed_at="to_rpn",
        )

    try:
        value, proof_steps = _eval_rpn_fraction(rpn)
        trace.append(
            {
                "step": "evaluate_rational",
                "status": "ok",
                "proof_step_count": len(proof_steps),
                "proof_steps": proof_steps,
            }
        )
    except ZeroDivisionError as exc:
        trace.append({"step": "evaluate_rational", "status": "error", "reason": "DIVISION_BY_ZERO"})
        return _error_result(
            input_text,
            normalized_input,
            trace,
            status="invalid_input",
            code="DIVISION_BY_ZERO",
            message=str(exc),
            failed_at="evaluate_rational",
        )
    except _RationalEvaluationError as exc:
        trace.append({"step": "evaluate_rational", "status": "error", "reason": exc.code})
        return _error_result(
            input_text,
            normalized_input,
            trace,
            status=exc.status,
            code=exc.code,
            message=str(exc),
            failed_at="evaluate_rational",
        )
    except ValueError as exc:
        trace.append({"step": "evaluate_rational", "status": "error", "reason": "EXPRESSION_INVALID"})
        return _error_result(
            input_text,
            normalized_input,
            trace,
            status="invalid_input",
            code="EXPRESSION_INVALID",
            message=str(exc),
            failed_at="evaluate_rational",
        )

    result = _result_payload(value)
    trace.append({"step": "normalize_result", "status": "ok"})
    verification = {
        "status": "exact_fraction_arithmetic",
        "result_exact": True,
        "proof_step_count": len(proof_steps),
    }
    trace_meta = build_trace_meta(
        pipeline=MODE,
        mode=MODE,
        status="solved",
        user_input=input_text,
        normalized_input=normalized_input,
        steps=trace,
        output=result["text"],
        result=result,
        verification=verification,
        claim_scope=CLAIM_SCOPE_SOLVED,
        extra={
            "proof_steps": proof_steps,
            "component_versions": list(_COMPONENT_VERSIONS),
        },
    )
    return {
        "status": "solved",
        "mode": MODE,
        "input": input_text,
        "normalized_input": normalized_input,
        "result": result,
        "trace": trace,
        "trace_meta": trace_meta,
        "canonical_trace": trace_meta,
        "proof_steps": proof_steps,
        "component_versions": list(_COMPONENT_VERSIONS),
        "verification": verification,
        "claim_scope": CLAIM_SCOPE_SOLVED,
    }


def _tokenize_rational_expression(expression: str) -> list[str]:
    compact = expression.replace(" ", "")
    compact = _normalize_decimal_commas(compact)

    tokens: list[str] = []
    pos = 0
    while pos < len(compact):
        match_number = _NUMBER_RE.match(compact, pos)
        if match_number:
            tokens.append(match_number.group(0))
            pos = match_number.end()
            continue

        char = compact[pos]
        if char in "+-*/^(),":
            tokens.append(char)
            pos += 1
            continue

        match_ident = _IDENTIFIER_RE.match(compact, pos)
        if match_ident:
            ident = match_ident.group(0).lower()
            if ident not in _SUPPORTED_FUNCTIONS:
                raise _RationalParseError(
                    "UNSUPPORTED_EXPRESSION",
                    f"Unsupported identifier: {ident}",
                    status="unsupported_expression",
                )
            tokens.append(ident)
            pos = match_ident.end()
            continue

        raise _RationalParseError(
            "UNSUPPORTED_EXPRESSION",
            f"Unsupported character: {char}",
            status="unsupported_expression",
        )

    if not tokens:
        raise _RationalParseError("EMPTY_EXPRESSION", "Expression is empty.")
    return tokens


def _normalize_decimal_commas(expression: str) -> str:
    # Keep argument separators in function calls (e.g. root(8,3)) while still
    # accepting decimal commas in numbers (e.g. 1,5 + 2).
    protected = _protect_function_argument_commas(expression)
    normalized = re.sub(r"(?<=\d),(?=\d)", ".", protected)
    return normalized.replace(";", ",")


def _protect_function_argument_commas(expression: str) -> str:
    chars: list[str] = []
    stack: list[str | None] = []
    last_identifier: str | None = None
    pos = 0

    while pos < len(expression):
        char = expression[pos]

        if char.isalpha() or char == "_":
            start = pos
            pos += 1
            while pos < len(expression) and (expression[pos].isalnum() or expression[pos] == "_"):
                pos += 1
            last_identifier = expression[start:pos]
            chars.append(last_identifier)
            continue

        if char == "(":
            stack.append(last_identifier.lower() if last_identifier else None)
            chars.append(char)
            last_identifier = None
            pos += 1
            continue

        if char == ")":
            if stack:
                stack.pop()
            chars.append(char)
            last_identifier = None
            pos += 1
            continue

        if char == "," and stack and stack[-1] in _SUPPORTED_FUNCTIONS:
            chars.append(";")
        else:
            chars.append(char)
        last_identifier = None
        pos += 1

    return "".join(chars)


def _to_rpn(tokens: list[str]) -> list[str]:
    output: list[str] = []
    ops: list[str] = []
    prev_kind = "start"

    for token in tokens:
        if re.fullmatch(EXPR_NUMBER_PATTERN, token):
            output.append(token)
            prev_kind = "operand"
            continue

        if token in _SUPPORTED_FUNCTIONS:
            ops.append(token)
            prev_kind = "function"
            continue

        if token == ",":
            while ops and ops[-1] != "(":
                output.append(ops.pop())
            if not ops or ops[-1] != "(":
                raise _RationalParseError("EXPRESSION_INVALID", "Misplaced function argument separator.")
            prev_kind = "comma"
            continue

        if token in {"+", "-", "*", "/", "^"}:
            op = token
            if token in {"+", "-"} and prev_kind in {"start", "operator", "lparen", "comma"}:
                op = "u+" if token == "+" else "u-"

            while (
                ops
                and ops[-1] in _PRECEDENCE
                and (
                    (op not in _RIGHT_ASSOCIATIVE and _PRECEDENCE[ops[-1]] >= _PRECEDENCE[op])
                    or (op in _RIGHT_ASSOCIATIVE and _PRECEDENCE[ops[-1]] > _PRECEDENCE[op])
                )
            ):
                output.append(ops.pop())
            ops.append(op)
            prev_kind = "operator"
            continue

        if token == "(":
            ops.append(token)
            prev_kind = "lparen"
            continue

        if token == ")":
            while ops and ops[-1] != "(":
                output.append(ops.pop())
            if not ops:
                raise _RationalParseError("EXPRESSION_INVALID", "Unbalanced parentheses.")
            ops.pop()
            if ops and ops[-1] in _SUPPORTED_FUNCTIONS:
                output.append(ops.pop())
            prev_kind = "operand"
            continue

        raise _RationalParseError("EXPRESSION_INVALID", f"Unknown token: {token}")

    while ops:
        op = ops.pop()
        if op in {"(", ")"}:
            raise _RationalParseError("EXPRESSION_INVALID", "Unbalanced parentheses.")
        output.append(op)

    return output


def _eval_rpn_fraction(rpn: list[str]) -> tuple[Fraction, list[dict[str, Any]]]:
    stack: list[Fraction] = []
    proof_steps: list[dict[str, Any]] = []

    for token in rpn:
        if re.fullmatch(EXPR_NUMBER_PATTERN, token):
            stack.append(parse_rational_value(token))
            continue

        if token == "u-":
            if len(stack) < 1:
                raise ValueError("Malformed expression")
            value = -stack.pop()
            stack.append(value)
            proof_steps.append({"step": "unary_minus", "result": rational_to_string(value)})
            continue

        if token == "u+":
            if len(stack) < 1:
                raise ValueError("Malformed expression")
            value = +stack.pop()
            stack.append(value)
            proof_steps.append({"step": "unary_plus", "result": rational_to_string(value)})
            continue

        if token == "sqrt":
            if len(stack) < 1:
                raise ValueError("Malformed expression")
            value = stack.pop()
            result = _apply_exact_root(value, 2)
            stack.append(result)
            proof_steps.append(
                {
                    "step": "sqrt_exact",
                    "input": rational_to_string(value),
                    "result": rational_to_string(result),
                }
            )
            continue

        if token == "root":
            if len(stack) < 2:
                raise ValueError("Malformed expression")
            degree_value = stack.pop()
            radicand = stack.pop()
            degree = _degree_from_fraction(degree_value)
            result = _apply_exact_root(radicand, degree)
            stack.append(result)
            proof_steps.append(
                {
                    "step": "root_exact",
                    "input": rational_to_string(radicand),
                    "degree": degree,
                    "result": rational_to_string(result),
                }
            )
            continue

        if len(stack) < 2:
            raise ValueError("Malformed expression")

        b = stack.pop()
        a = stack.pop()
        if token == "+":
            result = a + b
            proof_steps.append(
                {
                    "step": "add",
                    "lhs": rational_to_string(a),
                    "rhs": rational_to_string(b),
                    "result": rational_to_string(result),
                }
            )
        elif token == "-":
            result = a - b
            proof_steps.append(
                {
                    "step": "sub",
                    "lhs": rational_to_string(a),
                    "rhs": rational_to_string(b),
                    "result": rational_to_string(result),
                }
            )
        elif token == "*":
            result = a * b
            proof_steps.append(
                {
                    "step": "mul",
                    "lhs": rational_to_string(a),
                    "rhs": rational_to_string(b),
                    "result": rational_to_string(result),
                }
            )
        elif token == "/":
            if b == 0:
                raise ZeroDivisionError("division by zero")
            result = a / b
            proof_steps.append(
                {
                    "step": "div",
                    "lhs": rational_to_string(a),
                    "rhs": rational_to_string(b),
                    "result": rational_to_string(result),
                }
            )
        elif token == "^":
            result = _apply_exact_power(a, b)
            proof_steps.append(
                {
                    "step": "pow_exact",
                    "base": rational_to_string(a),
                    "exponent": rational_to_string(b),
                    "result": rational_to_string(result),
                }
            )
        else:
            raise ValueError("Unknown operator")

        stack.append(result)

    if len(stack) != 1:
        raise ValueError("Malformed expression")
    return stack[0], proof_steps


def _apply_exact_power(base: Fraction, exponent: Fraction) -> Fraction:
    if exponent.denominator != 1:
        raise _RationalEvaluationError(
            "POWER_EXPONENT_UNSUPPORTED",
            "Power exponent must be an integer.",
            status="unsupported_expression",
        )

    exponent_int = int(exponent)
    if abs(exponent_int) > MAX_POWER_ABS_EXPONENT:
        raise _RationalEvaluationError(
            "POWER_RESULT_TOO_LARGE",
            f"Absolute exponent exceeds supported limit ({MAX_POWER_ABS_EXPONENT}).",
            status="unsupported_expression",
        )

    if exponent_int < 0 and base == 0:
        raise _RationalEvaluationError(
            "DIVISION_BY_ZERO",
            "Negative exponent with base 0 is not allowed.",
            status="invalid_input",
        )

    try:
        if exponent_int >= 0:
            result = base**exponent_int
        else:
            result = Fraction(1, 1) / (base ** abs(exponent_int))
    except OverflowError as exc:
        raise _RationalEvaluationError(
            "POWER_UNSUPPORTED",
            "Power operation exceeded deterministic limits.",
            status="unsupported_expression",
        ) from exc

    if _fraction_exceeds_limits(result):
        raise _RationalEvaluationError(
            "POWER_RESULT_TOO_LARGE",
            "Power result exceeds deterministic rational size limits.",
            status="unsupported_expression",
        )
    return result


def _degree_from_fraction(value: Fraction) -> int:
    if value.denominator != 1:
        raise _RationalEvaluationError(
            "ROOT_DEGREE_UNSUPPORTED",
            "Root degree must be an integer.",
            status="unsupported_expression",
        )
    return int(value)


def _apply_exact_root(value: Fraction, degree: int) -> Fraction:
    if degree < 2 or degree > MAX_ROOT_DEGREE:
        raise _RationalEvaluationError(
            "ROOT_DEGREE_UNSUPPORTED",
            f"Root degree must be between 2 and {MAX_ROOT_DEGREE}.",
            status="unsupported_expression",
        )

    if value < 0:
        raise _RationalEvaluationError(
            "ROOT_NEGATIVE_UNSUPPORTED",
            "Negative radicands are outside the rational-real root scope.",
            status="unsupported_expression",
        )

    if _fraction_exceeds_limits(value):
        raise _RationalEvaluationError(
            "ROOT_UNSUPPORTED",
            "Root input exceeds deterministic rational size limits.",
            status="unsupported_expression",
        )

    num_root = _exact_nth_root(value.numerator, degree)
    den_root = _exact_nth_root(value.denominator, degree)
    if num_root is None or den_root is None:
        raise _RationalEvaluationError(
            "ROOT_NOT_EXACT",
            "Root is not exact in rational arithmetic.",
            status="unsupported_expression",
        )

    result = Fraction(num_root, den_root)
    if _fraction_exceeds_limits(result):
        raise _RationalEvaluationError(
            "ROOT_UNSUPPORTED",
            "Root result exceeds deterministic rational size limits.",
            status="unsupported_expression",
        )
    return result


def _exact_nth_root(value: int, degree: int) -> int | None:
    if value < 0:
        return None
    if value in {0, 1}:
        return value
    if degree == 2:
        root = int(value**0.5)
        while (root + 1) * (root + 1) <= value:
            root += 1
        while root * root > value:
            root -= 1
        return root if root * root == value else None

    low = 1
    high = 1 << ((value.bit_length() + degree - 1) // degree + 1)
    while low <= high:
        mid = (low + high) // 2
        powered = mid**degree
        if powered == value:
            return mid
        if powered < value:
            low = mid + 1
        else:
            high = mid - 1
    return None


def _fraction_exceeds_limits(value: Fraction) -> bool:
    return value.numerator.bit_length() > MAX_RATIONAL_BITS or value.denominator.bit_length() > MAX_RATIONAL_BITS


def _result_payload(value: Fraction) -> dict[str, Any]:
    return {
        "type": "rational",
        "numerator": value.numerator,
        "denominator": value.denominator,
        "text": rational_to_string(value),
    }


def _error_result(
    input_text: Any,
    normalized_input: str,
    trace: list[dict[str, Any]],
    *,
    status: str,
    code: str,
    message: str,
    failed_at: str,
) -> dict[str, Any]:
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
        extra={"component_versions": list(_COMPONENT_VERSIONS)},
    )
    return {
        "status": status,
        "mode": MODE,
        "input": input_text,
        "normalized_input": normalized_input,
        "result": None,
        "trace": trace,
        "trace_meta": trace_meta,
        "canonical_trace": trace_meta,
        "component_versions": list(_COMPONENT_VERSIONS),
        "verification": {"status": "not_reached"},
        "claim_scope": CLAIM_SCOPE_SAFE_SHUTDOWN,
        "error": {
            "code": code,
            "message": message,
        },
    }
