from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
import re

ERROR_MESSAGES = {
    "QUADRATIC_EQUATION_PARSE_ERROR": "quadratic equation expression could not be parsed",
    "QUADRATIC_EQUATION_UNSUPPORTED_TOKEN": "quadratic equation expression contains an unsupported token",
    "QUADRATIC_EQUATION_UNSUPPORTED_DEGREE": "polynomial degree above two is outside the quadratic preview MVP scope",
    "QUADRATIC_EQUATION_UNSUPPORTED_DIVISION_BY_VARIABLE": "division by a variable expression is outside the quadratic preview MVP scope",
    "QUADRATIC_EQUATION_DIVISION_BY_ZERO": "division by zero is not allowed",
    "QUADRATIC_EQUATION_UNSUPPORTED_POWER": "only x^2 is supported in the quadratic preview MVP",
}

_UNSUPPORTED_FUNCTION_PATTERN = re.compile(r"\b(?:sin|cos|tan|log|sqrt)\s*\(", re.IGNORECASE)
_UNSUPPORTED_VARIABLE_PATTERN = re.compile(r"[a-wyzA-WYZ]")
_NUMBER_PATTERN = re.compile(r"(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?")


@dataclass(frozen=True)
class QuadraticForm:
    quadratic: Fraction
    linear: Fraction
    constant: Fraction


class QuadraticParseError(ValueError):
    def __init__(self, code: str, unsupported: bool = False):
        super().__init__(ERROR_MESSAGES.get(code, code))
        self.code = code
        self.unsupported = unsupported


class QuadraticSideParser:
    def __init__(self, tokens: list[str]) -> None:
        self.tokens = tokens
        self.pos = 0

    def parse(self) -> QuadraticForm:
        form = self._parse_expression()
        if self.pos != len(self.tokens):
            raise QuadraticParseError("QUADRATIC_EQUATION_PARSE_ERROR")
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
            raise QuadraticParseError("QUADRATIC_EQUATION_UNSUPPORTED_POWER", unsupported=True)
        if base.quadratic != 0:
            raise QuadraticParseError("QUADRATIC_EQUATION_UNSUPPORTED_DEGREE", unsupported=True)
        if base.linear == 0 and base.constant != 0:
            return QuadraticForm(Fraction(0), Fraction(0), base.constant * base.constant)
        if base.linear != 1 or base.constant != 0:
            raise QuadraticParseError("QUADRATIC_EQUATION_UNSUPPORTED_POWER", unsupported=True)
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
                raise QuadraticParseError("QUADRATIC_EQUATION_PARSE_ERROR")
            self._consume()
            return form
        if token == "x":
            self._consume()
            return QuadraticForm(Fraction(0), Fraction(1), Fraction(0))
        if token is not None and _NUMBER_PATTERN.fullmatch(token):
            self._consume()
            return QuadraticForm(Fraction(0), Fraction(0), Fraction(token))
        raise QuadraticParseError("QUADRATIC_EQUATION_PARSE_ERROR")

    def _peek(self) -> str | None:
        if self.pos >= len(self.tokens):
            return None
        return self.tokens[self.pos]

    def _consume(self) -> str:
        token = self.tokens[self.pos]
        self.pos += 1
        return token


def tokenize_quadratic_side(expression: str) -> list[str]:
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
        raise QuadraticParseError("QUADRATIC_EQUATION_UNSUPPORTED_TOKEN", unsupported=True)
    return tokens


def prepare_quadratic_side_for_parser(expression: str) -> tuple[str, list[str]]:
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


def check_scope(normalized_input: str) -> str | None:
    if _UNSUPPORTED_FUNCTION_PATTERN.search(normalized_input):
        return "QUADRATIC_EQUATION_UNSUPPORTED_FUNCTION"
    if "x" not in normalized_input:
        if _UNSUPPORTED_VARIABLE_PATTERN.search(normalized_input):
            return "QUADRATIC_EQUATION_UNSUPPORTED_VARIABLE"
        return "QUADRATIC_EQUATION_MISSING_VARIABLE"
    if _UNSUPPORTED_VARIABLE_PATTERN.search(normalized_input):
        return "QUADRATIC_EQUATION_UNSUPPORTED_VARIABLE"
    return None


def normalize_input(expression: str) -> str:
    normalized = expression.strip().lower()
    normalized = re.sub(r"(?<=\d),(?=\d)", ".", normalized)
    normalized = re.sub(r"\s+", " ", normalized)
    return normalized


def split_normalized_equation(normalized_input: str) -> tuple[str, str]:
    lhs, rhs = normalized_input.split("=", 1)
    return lhs.strip(), rhs.strip()


def _add_forms(a: QuadraticForm, b: QuadraticForm) -> QuadraticForm:
    return QuadraticForm(a.quadratic + b.quadratic, a.linear + b.linear, a.constant + b.constant)


def _sub_forms(a: QuadraticForm, b: QuadraticForm) -> QuadraticForm:
    return QuadraticForm(a.quadratic - b.quadratic, a.linear - b.linear, a.constant - b.constant)


def _neg_form(form: QuadraticForm) -> QuadraticForm:
    return QuadraticForm(-form.quadratic, -form.linear, -form.constant)


def _mul_forms(a: QuadraticForm, b: QuadraticForm) -> QuadraticForm:
    if _degree(a) > 0 and _degree(b) > 0:
        raise QuadraticParseError("QUADRATIC_EQUATION_UNSUPPORTED_DEGREE", unsupported=True)
    values = [a.constant, a.linear, a.quadratic]
    other = [b.constant, b.linear, b.quadratic]
    coeffs = [Fraction(0), Fraction(0), Fraction(0), Fraction(0), Fraction(0)]
    for i, left in enumerate(values):
        for j, right in enumerate(other):
            coeffs[i + j] += left * right
    if coeffs[3] != 0 or coeffs[4] != 0:
        raise QuadraticParseError("QUADRATIC_EQUATION_UNSUPPORTED_DEGREE", unsupported=True)
    return QuadraticForm(coeffs[2], coeffs[1], coeffs[0])


def _div_forms(a: QuadraticForm, b: QuadraticForm) -> QuadraticForm:
    if b.quadratic != 0 or b.linear != 0:
        raise QuadraticParseError("QUADRATIC_EQUATION_UNSUPPORTED_DIVISION_BY_VARIABLE", unsupported=True)
    if b.constant == 0:
        raise QuadraticParseError("QUADRATIC_EQUATION_DIVISION_BY_ZERO")
    return QuadraticForm(a.quadratic / b.constant, a.linear / b.constant, a.constant / b.constant)


def _degree(form: QuadraticForm) -> int:
    if form.quadratic != 0:
        return 2
    if form.linear != 0:
        return 1
    return 0


__all__ = [
    "QuadraticForm",
    "QuadraticParseError",
    "QuadraticSideParser",
    "tokenize_quadratic_side",
    "prepare_quadratic_side_for_parser",
    "check_scope",
    "normalize_input",
    "split_normalized_equation",
]
