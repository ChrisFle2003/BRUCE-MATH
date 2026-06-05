from __future__ import annotations

import re
from fractions import Fraction
from typing import Any

from .calculator import EXPR_NUMBER_PATTERN, tokenize_expression, to_rpn
from .trace_logger import build_trace_meta


MODE = "rational_arithmetic"
CLAIM_SCOPE_SOLVED = "exact_rational_arithmetic_mvp"
CLAIM_SCOPE_SAFE_SHUTDOWN = "no_claim_safe_shutdown"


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
        tokens = tokenize_expression(normalized_input)
        trace.append({"step": "tokenize", "status": "ok", "token_count": len(tokens)})
    except ValueError as exc:
        code = "UNSUPPORTED_EXPRESSION" if _has_unsupported_tokens(normalized_input) else "EXPRESSION_INVALID"
        trace.append({"step": "tokenize", "status": "error", "reason": code})
        return _error_result(
            input_text,
            normalized_input,
            trace,
            status="unsupported_expression" if code == "UNSUPPORTED_EXPRESSION" else "invalid_input",
            code=code,
            message=str(exc),
            failed_at="tokenize",
        )

    try:
        rpn = to_rpn(tokens)
        trace.append({"step": "to_rpn", "status": "ok", "token_count": len(rpn)})
    except ValueError as exc:
        trace.append({"step": "to_rpn", "status": "error", "reason": "EXPRESSION_INVALID"})
        return _error_result(
            input_text,
            normalized_input,
            trace,
            status="invalid_input",
            code="EXPRESSION_INVALID",
            message=str(exc),
            failed_at="to_rpn",
        )

    try:
        value = _eval_rpn_fraction(rpn)
        trace.append({"step": "evaluate_rational", "status": "ok"})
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
    trace_meta = build_trace_meta(
        pipeline=MODE,
        mode=MODE,
        status="solved",
        user_input=input_text,
        normalized_input=normalized_input,
        steps=trace,
        output=result["text"],
        result=result,
        verification={"status": "exact_fraction_arithmetic"},
        claim_scope=CLAIM_SCOPE_SOLVED,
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
        "verification": {"status": "exact_fraction_arithmetic"},
        "claim_scope": CLAIM_SCOPE_SOLVED,
    }


def _eval_rpn_fraction(rpn: list[str]) -> Fraction:
    stack: list[Fraction] = []
    for token in rpn:
        if re.fullmatch(EXPR_NUMBER_PATTERN, token):
            stack.append(parse_rational_value(token))
            continue
        if token == "u-":
            if len(stack) < 1:
                raise ValueError("Malformed expression")
            stack.append(-stack.pop())
            continue
        if token == "u+":
            if len(stack) < 1:
                raise ValueError("Malformed expression")
            stack.append(+stack.pop())
            continue
        if len(stack) < 2:
            raise ValueError("Malformed expression")
        b = stack.pop()
        a = stack.pop()
        if token == "+":
            stack.append(a + b)
        elif token == "-":
            stack.append(a - b)
        elif token == "*":
            stack.append(a * b)
        elif token == "/":
            if b == 0:
                raise ZeroDivisionError("division by zero")
            stack.append(a / b)
        else:
            raise ValueError("Unknown operator")
    if len(stack) != 1:
        raise ValueError("Malformed expression")
    return stack[0]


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
        "verification": {"status": "not_reached"},
        "claim_scope": CLAIM_SCOPE_SAFE_SHUTDOWN,
        "error": {
            "code": code,
            "message": message,
        },
    }


def _has_unsupported_tokens(expression: str) -> bool:
    compact = expression.replace(" ", "")
    compact = re.sub(r"(?<=\d),(?=\d)", ".", compact)
    raw_tokens = re.findall(rf"{EXPR_NUMBER_PATTERN}|[()+\-*/]", compact)
    consumed = "".join(raw_tokens)
    return consumed != compact
