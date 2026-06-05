from __future__ import annotations

from typing import Any

from .calculator import evaluate_expression_no_eval, execute_operation, numbers_equal, parse_number


def verify_result(
    operation: str,
    slots: dict[str, Any],
    result: int | float | None,
    formula: dict[str, Any],
) -> bool:
    if result is None:
        return False
    expected_formulas = {
        "multiply": "a * b",
        "add": "a + b",
        "subtract": "a - b",
        "divide": "a / b",
        "expression_eval": "no_eval_infix_arithmetic",
    }
    expected_formula = expected_formulas.get(operation)
    if expected_formula is None:
        return False
    if operation == "expression_eval":
        expression = str(slots.get("expression", ""))
        try:
            expected_result = evaluate_expression_no_eval(expression)
        except (ValueError, ZeroDivisionError):
            return False
    else:
        try:
            a = parse_number(slots["a"])
            b = parse_number(slots["b"])
            expected_result = execute_operation(operation, a, b)
        except (KeyError, ValueError, ZeroDivisionError):
            return False
    return (
        formula.get("status") == "active"
        and formula.get("expression") == expected_formula
        and numbers_equal(result, expected_result)
    )
