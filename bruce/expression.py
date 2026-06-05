from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .versioning import get_core_component_versions

EXPRESSION_NODE_TYPES = {"number", "symbol", "add", "sub", "mul", "div", "pow"}
EXPRESSION_COMPONENT_IDS = ("expression_tree_mvp", "expression_parser_parentheses")


class ExpressionError(ValueError):
    pass


class ExpressionParseError(ExpressionError):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


@dataclass(frozen=True)
class ExpressionNode:
    node_type: str
    value: int | float | None = None
    name: str | None = None
    left: "ExpressionNode | None" = None
    right: "ExpressionNode | None" = None


def expression_to_dict(node: ExpressionNode) -> dict[str, Any]:
    _validate_node(node)
    if node.node_type == "number":
        return {"type": "number", "value": node.value}
    if node.node_type == "symbol":
        return {"type": "symbol", "name": node.name}
    return {
        "type": node.node_type,
        "left": expression_to_dict(node.left),
        "right": expression_to_dict(node.right),
    }


def expression_from_dict(data: Any) -> ExpressionNode:
    if not isinstance(data, dict):
        raise ExpressionError("EXPRESSION_NOT_OBJECT")

    node_type = data.get("type")
    if not isinstance(node_type, str) or node_type not in EXPRESSION_NODE_TYPES:
        raise ExpressionError("EXPRESSION_INVALID_TYPE")

    if node_type == "number":
        value = data.get("value")
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ExpressionError("EXPRESSION_INVALID_NUMBER")
        return ExpressionNode(node_type="number", value=int(value) if isinstance(value, float) and value.is_integer() else value)

    if node_type == "symbol":
        name = data.get("name")
        if not isinstance(name, str) or not name.strip() or not name.replace("_", "a").isalnum():
            raise ExpressionError("EXPRESSION_INVALID_SYMBOL")
        return ExpressionNode(node_type="symbol", name=name)

    left = expression_from_dict(data.get("left"))
    right = expression_from_dict(data.get("right"))
    return ExpressionNode(node_type=node_type, left=left, right=right)


def expression_to_string(node: ExpressionNode) -> str:
    _validate_node(node)
    return _to_string(node, parent_precedence=-1, is_right_child=False)


def parse_expression(text: str) -> ExpressionNode:
    tokens = _tokenize(text)
    if not tokens:
        raise ExpressionParseError("EMPTY_EXPRESSION", "Expression is empty.")

    parser = _Parser(tokens)
    node = parser.parse_expression(0)
    if parser.has_remaining():
        kind, _ = parser.tokens[parser.pos]
        if kind == "RPAREN":
            raise ExpressionParseError("UNBALANCED_PARENTHESES", "Unexpected ')' in expression.")
        raise ExpressionParseError("UNSUPPORTED_EXPRESSION", "Trailing tokens remain.")
    _validate_node(node)
    return node


def analyze_expression(text: Any) -> dict[str, Any]:
    component_versions = _expression_component_versions()
    trace: list[dict[str, Any]] = []
    trace.append(
        {
            "step": "component_version",
            "status": "ok",
            "component_id": "expression_parser_parentheses",
            "version": "v2",
        }
    )
    if not isinstance(text, str):
        trace.append({"step": "tokenize", "status": "error", "reason": "INPUT_NOT_STRING"})
        return {
            "status": "invalid_input",
            "input": text,
            "component_versions": component_versions,
            "expression": None,
            "normalized_string": None,
            "trace": trace,
        }

    try:
        tokens = _tokenize(text)
        trace.append({"step": "tokenize", "status": "ok", "token_count": len(tokens)})
    except ExpressionParseError as exc:
        trace.append({"step": "tokenize", "status": "error", "reason": exc.code})
        return {
            "status": _status_from_code(exc.code),
            "input": text,
            "component_versions": component_versions,
            "expression": None,
            "normalized_string": None,
            "trace": trace,
        }

    try:
        parser = _Parser(tokens)
        node = parser.parse_expression(0)
        if parser.has_remaining():
            kind, _ = parser.tokens[parser.pos]
            if kind == "RPAREN":
                raise ExpressionParseError("UNBALANCED_PARENTHESES", "Unexpected ')' in expression.")
            raise ExpressionParseError("UNSUPPORTED_EXPRESSION", "Trailing tokens remain.")
        trace.append({"step": "parse", "status": "ok"})
    except ExpressionParseError as exc:
        trace.append({"step": "parse", "status": "error", "reason": exc.code})
        return {
            "status": _status_from_code(exc.code),
            "input": text,
            "component_versions": component_versions,
            "expression": None,
            "normalized_string": None,
            "trace": trace,
        }

    try:
        payload = expression_to_dict(node)
        normalized = expression_to_string(node)
        trace.append({"step": "serialize", "status": "ok"})
    except ExpressionError as exc:
        trace.append({"step": "serialize", "status": "error", "reason": str(exc)})
        return {
            "status": "invalid_input",
            "input": text,
            "component_versions": component_versions,
            "expression": None,
            "normalized_string": None,
            "trace": trace,
        }

    return {
        "status": "parsed",
        "input": text,
        "component_versions": component_versions,
        "expression": payload,
        "normalized_string": normalized,
        "trace": trace,
    }


def _status_from_code(code: str) -> str:
    if code in {"UNSUPPORTED_FUNCTION", "UNSUPPORTED_CHARACTER", "UNSUPPORTED_EXPRESSION"}:
        return "unsupported_expression"
    return "invalid_input"


def _expression_component_versions() -> list[dict[str, str]]:
    selected: list[dict[str, str]] = []
    for item in get_core_component_versions():
        if item.get("component_id") in EXPRESSION_COMPONENT_IDS:
            selected.append(item)
    return selected


def _validate_node(node: ExpressionNode | None) -> None:
    if not isinstance(node, ExpressionNode):
        raise ExpressionError("EXPRESSION_NODE_REQUIRED")
    if node.node_type not in EXPRESSION_NODE_TYPES:
        raise ExpressionError("EXPRESSION_INVALID_TYPE")

    if node.node_type == "number":
        if isinstance(node.value, bool) or not isinstance(node.value, (int, float)):
            raise ExpressionError("EXPRESSION_INVALID_NUMBER")
        return

    if node.node_type == "symbol":
        if not isinstance(node.name, str) or not node.name.strip() or not node.name.replace("_", "a").isalnum():
            raise ExpressionError("EXPRESSION_INVALID_SYMBOL")
        return

    if node.left is None or node.right is None:
        raise ExpressionError("EXPRESSION_BINARY_CHILD_MISSING")
    _validate_node(node.left)
    _validate_node(node.right)


def _precedence(node_type: str) -> int:
    if node_type in {"add", "sub"}:
        return 1
    if node_type in {"mul", "div"}:
        return 2
    if node_type == "pow":
        return 3
    return 4


def _op_symbol(node_type: str) -> str:
    return {
        "add": "+",
        "sub": "-",
        "mul": "*",
        "div": "/",
        "pow": "^",
    }[node_type]


def _to_string(node: ExpressionNode, parent_precedence: int, is_right_child: bool) -> str:
    if node.node_type == "number":
        return str(int(node.value)) if isinstance(node.value, float) and node.value.is_integer() else str(node.value)
    if node.node_type == "symbol":
        return str(node.name)

    current = _precedence(node.node_type)
    left = _to_string(node.left, current, False)
    right = _to_string(node.right, current, True)
    text = f"{left} {_op_symbol(node.node_type)} {right}"

    need_parens = current < parent_precedence
    if node.node_type == "pow" and is_right_child and current == parent_precedence:
        need_parens = True
    if need_parens:
        return f"({text})"
    return text


def _tokenize(text: str) -> list[tuple[str, str]]:
    tokens: list[tuple[str, str]] = []
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if ch.isspace():
            i += 1
            continue

        if ch.isdigit() or ch == ".":
            start = i
            dot_count = 0
            while i < n and (text[i].isdigit() or text[i] == "."):
                if text[i] == ".":
                    dot_count += 1
                    if dot_count > 1:
                        raise ExpressionParseError("INVALID_NUMBER", "Invalid numeric token.")
                i += 1
            raw = text[start:i]
            if raw == ".":
                raise ExpressionParseError("INVALID_NUMBER", "Invalid numeric token.")
            value = float(raw)
            parsed = int(value) if value.is_integer() else value
            tokens.append(("NUMBER", str(parsed)))
            continue

        if ch.isalpha() or ch == "_":
            start = i
            while i < n and (text[i].isalnum() or text[i] == "_"):
                i += 1
            name = text[start:i]
            j = i
            while j < n and text[j].isspace():
                j += 1
            if j < n and text[j] == "(":
                raise ExpressionParseError("UNSUPPORTED_FUNCTION", "Functions are not supported.")
            tokens.append(("SYMBOL", name))
            continue

        if ch in "+-*/^":
            tokens.append(("OP", ch))
            i += 1
            continue

        if ch == "(":
            tokens.append(("LPAREN", ch))
            i += 1
            continue

        if ch == ")":
            tokens.append(("RPAREN", ch))
            i += 1
            continue

        raise ExpressionParseError("UNSUPPORTED_CHARACTER", f"Unsupported character: {ch}")

    return tokens


class _Parser:
    def __init__(self, tokens: list[tuple[str, str]]):
        self.tokens = tokens
        self.pos = 0

    def has_remaining(self) -> bool:
        return self.pos < len(self.tokens)

    def parse_expression(self, min_precedence: int) -> ExpressionNode:
        left = self._parse_primary()

        while self.pos < len(self.tokens):
            kind, value = self.tokens[self.pos]
            if kind != "OP":
                break
            precedence, right_assoc, node_type = self._op_info(value)
            if precedence < min_precedence:
                break

            self.pos += 1
            next_min = precedence if right_assoc else precedence + 1
            right = self.parse_expression(next_min)
            left = ExpressionNode(node_type=node_type, left=left, right=right)

        return left

    def _parse_primary(self) -> ExpressionNode:
        if self.pos >= len(self.tokens):
            raise ExpressionParseError("INVALID_SYNTAX", "Unexpected end of expression.")

        kind, value = self.tokens[self.pos]
        self.pos += 1

        if kind == "NUMBER":
            parsed = float(value)
            num = int(parsed) if parsed.is_integer() else parsed
            return ExpressionNode(node_type="number", value=num)

        if kind == "SYMBOL":
            return ExpressionNode(node_type="symbol", name=value)

        if kind == "LPAREN":
            nested = self.parse_expression(0)
            if self.pos >= len(self.tokens):
                raise ExpressionParseError("UNBALANCED_PARENTHESES", "Missing ')' in expression.")
            close_kind, _ = self.tokens[self.pos]
            if close_kind != "RPAREN":
                raise ExpressionParseError("UNBALANCED_PARENTHESES", "Missing ')' in expression.")
            self.pos += 1
            return nested

        raise ExpressionParseError("INVALID_SYNTAX", "Expected primary token.")

    @staticmethod
    def _op_info(symbol: str) -> tuple[int, bool, str]:
        mapping = {
            "+": (1, False, "add"),
            "-": (1, False, "sub"),
            "*": (2, False, "mul"),
            "/": (2, False, "div"),
            "^": (3, True, "pow"),
        }
        if symbol not in mapping:
            raise ExpressionParseError("UNSUPPORTED_EXPRESSION", f"Unsupported operator: {symbol}")
        return mapping[symbol]
