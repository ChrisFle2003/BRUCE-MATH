from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
import re

ERROR_MESSAGES = {
    "LINEAR_EQUATION_PARSE_ERROR": "linear equation expression could not be parsed",
    "LINEAR_EQUATION_UNSUPPORTED_TOKEN": "linear equation expression contains an unsupported token",
    "LINEAR_EQUATION_UNSUPPORTED_NONLINEAR_MULTIPLICATION": "nonlinear multiplication is outside the linear equation MVP scope",
    "LINEAR_EQUATION_UNSUPPORTED_DIVISION_BY_VARIABLE": "division by a variable expression is outside the linear equation MVP scope",
    "LINEAR_EQUATION_DIVISION_BY_ZERO": "division by zero is not allowed",
}

_UNSUPPORTED_FUNCTION_PATTERN = re.compile(r"\b(?:sin|cos|tan|log|sqrt)\s*\(", re.IGNORECASE)
_UNSUPPORTED_VARIABLE_PATTERN = re.compile(r"[a-wyzA-WYZ]")
_NUMBER_PATTERN = re.compile(r"(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?")


@dataclass(frozen=True)
class LinearForm:
    coefficient: Fraction
    constant: Fraction


class LinearParseError(ValueError):
    def __init__(self, code: str, unsupported: bool = False):
        super().__init__(ERROR_MESSAGES.get(code, code))
        self.code = code
        self.unsupported = unsupported


class LinearSideParser:
    def __init__(self, tokens: list[str]) -> None:
        self.tokens = tokens
        self.pos = 0

    def parse(self) -> LinearForm:
        if not self.tokens:
            raise LinearParseError("LINEAR_EQUATION_PARSE_ERROR")
        form = self._parse_expression()
        if self.pos != len(self.tokens):
            raise LinearParseError("LINEAR_EQUATION_PARSE_ERROR")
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
                raise LinearParseError("LINEAR_EQUATION_PARSE_ERROR")
            self._consume()
            return form
        if token == "x":
            self._consume()
            return LinearForm(Fraction(1), Fraction(0))
        if token is not None and _NUMBER_PATTERN.fullmatch(token):
            self._consume()
            return LinearForm(Fraction(0), Fraction(token))
        raise LinearParseError("LINEAR_EQUATION_PARSE_ERROR")

    def _peek(self) -> str | None:
        if self.pos >= len(self.tokens):
            return None
        return self.tokens[self.pos]

    def _consume(self) -> str:
        token = self.tokens[self.pos]
        self.pos += 1
        return token


def tokenize_linear_side(expression: str) -> list[str]:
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
        raise LinearParseError("LINEAR_EQUATION_UNSUPPORTED_TOKEN", unsupported=True)
    return tokens


def prepare_linear_side_for_parser(expression: str) -> tuple[str, list[str]]:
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


def normalize_input(expression: str) -> str:
    normalized = expression.strip().lower()
    normalized = re.sub(r"(?<=\d),(?=\d)", ".", normalized)
    normalized = re.sub(r"\s+", " ", normalized)
    return normalized


def split_normalized_equation(normalized_input: str) -> tuple[str, str]:
    lhs, rhs = normalized_input.split("=", 1)
    return lhs.strip(), rhs.strip()


def check_variable_scope(normalized_input: str) -> str | None:
    if "x" not in normalized_input:
        if _UNSUPPORTED_VARIABLE_PATTERN.search(normalized_input):
            return "LINEAR_EQUATION_UNSUPPORTED_VARIABLE"
        return "LINEAR_EQUATION_MISSING_VARIABLE"
    if _UNSUPPORTED_VARIABLE_PATTERN.search(normalized_input):
        return "LINEAR_EQUATION_UNSUPPORTED_VARIABLE"
    return None


def check_unsupported_scope(normalized_input: str) -> str | None:
    function_error = check_unsupported_function(normalized_input)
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


def check_unsupported_function(normalized_input: str) -> str | None:
    if _UNSUPPORTED_FUNCTION_PATTERN.search(normalized_input):
        return "LINEAR_EQUATION_UNSUPPORTED_FUNCTION"
    return None


def check_linear_side_scope(normalized_input: str) -> str | None:
    function_error = check_unsupported_function(normalized_input)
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


def _add_forms(a: LinearForm, b: LinearForm) -> LinearForm:
    return LinearForm(a.coefficient + b.coefficient, a.constant + b.constant)


def _sub_forms(a: LinearForm, b: LinearForm) -> LinearForm:
    return LinearForm(a.coefficient - b.coefficient, a.constant - b.constant)


def _neg_form(form: LinearForm) -> LinearForm:
    return LinearForm(-form.coefficient, -form.constant)


def _mul_forms(a: LinearForm, b: LinearForm) -> LinearForm:
    if a.coefficient != 0 and b.coefficient != 0:
        raise LinearParseError("LINEAR_EQUATION_UNSUPPORTED_NONLINEAR_MULTIPLICATION", unsupported=True)
    if a.coefficient == 0:
        return LinearForm(b.coefficient * a.constant, b.constant * a.constant)
    return LinearForm(a.coefficient * b.constant, a.constant * b.constant)


def _div_forms(a: LinearForm, b: LinearForm) -> LinearForm:
    if b.coefficient != 0:
        raise LinearParseError("LINEAR_EQUATION_UNSUPPORTED_DIVISION_BY_VARIABLE", unsupported=True)
    if b.constant == 0:
        raise LinearParseError("LINEAR_EQUATION_DIVISION_BY_ZERO")
    return LinearForm(a.coefficient / b.constant, a.constant / b.constant)


__all__ = [
    "LinearForm",
    "LinearParseError",
    "LinearSideParser",
    "tokenize_linear_side",
    "prepare_linear_side_for_parser",
    "normalize_input",
    "split_normalized_equation",
    "check_variable_scope",
    "check_unsupported_scope",
    "check_unsupported_function",
    "check_linear_side_scope",
]
