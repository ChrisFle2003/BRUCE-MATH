from __future__ import annotations

import re
from typing import Any


NUMBER_PATTERN = r"[+-]?(?:\d+(?:[.,]\d*)?|[.,]\d+)(?:[eE][+-]?\d+)?"
EXPR_NUMBER_PATTERN = r"(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?"


def normalize_math_input(text: str) -> str:
    normalized = text.strip().lower()
    normalized = re.sub(r"[?.!]+$", "", normalized).strip()
    normalized = re.sub(r"^(was ist|wieviel ist|what is|how much is)\s+", "", normalized).strip()
    normalized = re.sub(r"\s+", " ", normalized)
    return normalized


def extract_operation_and_slots(text: str) -> dict[str, Any] | None:
    normalized = normalize_math_input(text)
    if not normalized:
        return None

    patterns: tuple[tuple[str, str], ...] = (
        ("multiply", rf"({NUMBER_PATTERN})\s*(?:mal|\*)\s*({NUMBER_PATTERN})"),
        ("multiply", rf"multipliziere\s+({NUMBER_PATTERN})\s+mit\s+({NUMBER_PATTERN})"),
        ("multiply", rf"({NUMBER_PATTERN})\s*(?:times)\s*({NUMBER_PATTERN})"),
        ("multiply", rf"multiply\s+({NUMBER_PATTERN})\s+(?:by|with)\s+({NUMBER_PATTERN})"),
        ("add", rf"({NUMBER_PATTERN})\s*(?:plus|\+)\s*({NUMBER_PATTERN})"),
        ("add", rf"addiere\s+({NUMBER_PATTERN})\s+(?:und|mit)\s+({NUMBER_PATTERN})"),
        ("add", rf"add\s+({NUMBER_PATTERN})\s+(?:and|with)\s+({NUMBER_PATTERN})"),
        ("subtract", rf"({NUMBER_PATTERN})\s*(?:minus|-)\s*({NUMBER_PATTERN})"),
        ("subtract", rf"subtrahiere\s+({NUMBER_PATTERN})\s+(?:und|mit)\s+({NUMBER_PATTERN})"),
        ("subtract", rf"subtract\s+({NUMBER_PATTERN})\s+(?:and|with)\s+({NUMBER_PATTERN})"),
        ("divide", rf"({NUMBER_PATTERN})\s*(?:geteilt\s+durch|/)\s*({NUMBER_PATTERN})"),
        ("divide", rf"dividiere\s+({NUMBER_PATTERN})\s+durch\s+({NUMBER_PATTERN})"),
        ("divide", rf"({NUMBER_PATTERN})\s*(?:divided\s+by)\s*({NUMBER_PATTERN})"),
        ("divide", rf"divide\s+({NUMBER_PATTERN})\s+by\s+({NUMBER_PATTERN})"),
    )

    for operation, pattern in patterns:
        match = re.fullmatch(pattern, normalized)
        if match:
            return {
                "operation": operation,
                "slots": {"a": match.group(1), "b": match.group(2)},
            }
    return None


def extract_expression_candidate(text: str) -> str | None:
    normalized = normalize_math_input(text)
    if not normalized:
        return None
    if extract_operation_and_slots(normalized) is not None:
        return None
    expression = normalized
    replacements = (
        ("geteilt durch", "/"),
        ("divided by", "/"),
        (" mal ", " * "),
        (" times ", " * "),
        (" plus ", " + "),
        (" minus ", " - "),
    )
    for src, dst in replacements:
        expression = expression.replace(src, dst)

    expression = re.sub(r"(?<=\d),(?=\d)", ".", expression)
    expression = re.sub(r"\s+", " ", expression).strip()

    if not re.search(r"\d", expression):
        return None
    if not re.search(r"[()+\-*/]", expression):
        return None
    return expression


def tokenize_expression(expression: str) -> list[str]:
    compact = expression.replace(" ", "")
    compact = re.sub(r"(?<=\d),(?=\d)", ".", compact)

    raw_tokens = re.findall(rf"{EXPR_NUMBER_PATTERN}|[()+\-*/]", compact)
    if not raw_tokens or "".join(raw_tokens) != compact:
        raise ValueError("Invalid expression tokens")

    tokens: list[str] = []
    prev: str | None = None
    for token in raw_tokens:
        if token in ("-", "+") and (prev is None or prev in ("+", "-", "*", "/", "(", "u-", "u+")):
            tokens.append("u-" if token == "-" else "u+")
            prev = tokens[-1]
            continue
        tokens.append(token)
        prev = token
    return tokens


def to_rpn(tokens: list[str]) -> list[str]:
    output: list[str] = []
    ops: list[str] = []
    precedence = {"+": 1, "-": 1, "*": 2, "/": 2, "u-": 3, "u+": 3}
    right_associative = {"u-", "u+"}

    for token in tokens:
        if re.fullmatch(EXPR_NUMBER_PATTERN, token):
            output.append(token)
            continue
        if token in precedence:
            while (
                ops
                and ops[-1] in precedence
                and (
                    (token not in right_associative and precedence[ops[-1]] >= precedence[token])
                    or (token in right_associative and precedence[ops[-1]] > precedence[token])
                )
            ):
                output.append(ops.pop())
            ops.append(token)
            continue
        if token == "(":
            ops.append(token)
            continue
        if token == ")":
            while ops and ops[-1] != "(":
                output.append(ops.pop())
            if not ops or ops[-1] != "(":
                raise ValueError("Unbalanced parentheses")
            ops.pop()
            continue
        raise ValueError("Unknown token")

    while ops:
        op = ops.pop()
        if op in ("(", ")"):
            raise ValueError("Unbalanced parentheses")
        output.append(op)
    return output


def eval_rpn(rpn: list[str]) -> int | float:
    stack: list[int | float] = []
    for token in rpn:
        if re.fullmatch(EXPR_NUMBER_PATTERN, token):
            if "." in token or "e" in token:
                stack.append(float(token))
            else:
                stack.append(int(token))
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


def evaluate_expression_no_eval(expression: str) -> int | float:
    tokens = tokenize_expression(expression)
    rpn = to_rpn(tokens)
    return eval_rpn(rpn)


def execute_operation(operation: str, a: int | float, b: int | float) -> int | float:
    if operation == "multiply":
        return a * b
    if operation == "add":
        return a + b
    if operation == "subtract":
        return a - b
    if operation == "divide":
        if b == 0:
            raise ZeroDivisionError("division by zero")
        return a / b
    raise ValueError(f"Unsupported operation: {operation}")


def normalize_result(result: int | float) -> int | float:
    if isinstance(result, float):
        result = round(result, 12)
    if isinstance(result, float) and result.is_integer():
        return int(result)
    return result


def parse_number(value: Any) -> int | float:
    if isinstance(value, (int, float)):
        return value
    text = str(value).strip()
    text = text.replace(",", ".")
    number = float(text)
    if number.is_integer():
        return int(number)
    return number


def normalize_slots(operation: str, raw_slots: dict[str, Any]) -> dict[str, Any]:
    if operation == "expression_eval":
        return {"expression": str(raw_slots.get("expression", ""))}
    return {
        "a": parse_number(raw_slots["a"]),
        "b": parse_number(raw_slots["b"]),
    }


def numbers_equal(a: int | float, b: int | float) -> bool:
    return abs(float(a) - float(b)) <= 1e-12
