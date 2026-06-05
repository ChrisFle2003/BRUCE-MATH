import unittest

from bruce.expression import (
    ExpressionNode,
    ExpressionParseError,
    analyze_expression,
    expression_from_dict,
    expression_to_dict,
    expression_to_string,
    parse_expression,
)


class TestExpressionTree(unittest.TestCase):
    def test_number_node_to_dict(self) -> None:
        node = ExpressionNode(node_type="number", value=2)
        self.assertEqual(expression_to_dict(node), {"type": "number", "value": 2})

    def test_symbol_node_to_dict(self) -> None:
        node = ExpressionNode(node_type="symbol", name="x")
        self.assertEqual(expression_to_dict(node), {"type": "symbol", "name": "x"})

    def test_add_expression_to_dict(self) -> None:
        node = ExpressionNode(
            node_type="add",
            left=ExpressionNode(node_type="number", value=2),
            right=ExpressionNode(node_type="symbol", name="x"),
        )
        self.assertEqual(
            expression_to_dict(node),
            {
                "type": "add",
                "left": {"type": "number", "value": 2},
                "right": {"type": "symbol", "name": "x"},
            },
        )

    def test_expression_roundtrip_from_dict(self) -> None:
        data = {
            "type": "mul",
            "left": {
                "type": "add",
                "left": {"type": "number", "value": 2},
                "right": {"type": "symbol", "name": "x"},
            },
            "right": {"type": "number", "value": 3},
        }
        node = expression_from_dict(data)
        self.assertEqual(expression_to_dict(node), data)

    def test_expression_to_string_number(self) -> None:
        node = ExpressionNode(node_type="number", value=2)
        self.assertEqual(expression_to_string(node), "2")

    def test_expression_to_string_symbol(self) -> None:
        node = ExpressionNode(node_type="symbol", name="x")
        self.assertEqual(expression_to_string(node), "x")

    def test_expression_to_string_add(self) -> None:
        node = ExpressionNode(
            node_type="add",
            left=ExpressionNode(node_type="number", value=2),
            right=ExpressionNode(node_type="symbol", name="x"),
        )
        self.assertEqual(expression_to_string(node), "2 + x")

    def test_parse_number(self) -> None:
        node = parse_expression("2")
        self.assertEqual(expression_to_dict(node), {"type": "number", "value": 2})

    def test_parse_symbol(self) -> None:
        node = parse_expression("x")
        self.assertEqual(expression_to_dict(node), {"type": "symbol", "name": "x"})

    def test_parse_addition(self) -> None:
        node = parse_expression("2 + x")
        self.assertEqual(
            expression_to_dict(node),
            {
                "type": "add",
                "left": {"type": "number", "value": 2},
                "right": {"type": "symbol", "name": "x"},
            },
        )

    def test_parse_multiplication(self) -> None:
        node = parse_expression("2 * x")
        self.assertEqual(
            expression_to_dict(node),
            {
                "type": "mul",
                "left": {"type": "number", "value": 2},
                "right": {"type": "symbol", "name": "x"},
            },
        )

    def test_parse_power(self) -> None:
        node = parse_expression("x ^ 2")
        self.assertEqual(
            expression_to_dict(node),
            {
                "type": "pow",
                "left": {"type": "symbol", "name": "x"},
                "right": {"type": "number", "value": 2},
            },
        )

    def test_parse_simple_mixed_expression(self) -> None:
        node = parse_expression("2*x + 0")
        self.assertEqual(
            expression_to_dict(node),
            {
                "type": "add",
                "left": {
                    "type": "mul",
                    "left": {"type": "number", "value": 2},
                    "right": {"type": "symbol", "name": "x"},
                },
                "right": {"type": "number", "value": 0},
            },
        )

    def test_parse_parenthesized_symbol(self) -> None:
        node = parse_expression("(x)")
        self.assertEqual(expression_to_dict(node), {"type": "symbol", "name": "x"})

    def test_parse_parenthesized_addition(self) -> None:
        node = parse_expression("(2 + x)")
        self.assertEqual(
            expression_to_dict(node),
            {
                "type": "add",
                "left": {"type": "number", "value": 2},
                "right": {"type": "symbol", "name": "x"},
            },
        )

    def test_parse_multiplication_with_parentheses(self) -> None:
        node = parse_expression("2 * (x + 1)")
        self.assertEqual(
            expression_to_dict(node),
            {
                "type": "mul",
                "left": {"type": "number", "value": 2},
                "right": {
                    "type": "add",
                    "left": {"type": "symbol", "name": "x"},
                    "right": {"type": "number", "value": 1},
                },
            },
        )

    def test_parse_parenthesized_multiplication_plus_zero(self) -> None:
        node = parse_expression("(2*x) + 0")
        self.assertEqual(
            expression_to_dict(node),
            {
                "type": "add",
                "left": {
                    "type": "mul",
                    "left": {"type": "number", "value": 2},
                    "right": {"type": "symbol", "name": "x"},
                },
                "right": {"type": "number", "value": 0},
            },
        )

    def test_parse_power_of_parenthesized_expression(self) -> None:
        node = parse_expression("(x + 1) ^ 2")
        self.assertEqual(
            expression_to_dict(node),
            {
                "type": "pow",
                "left": {
                    "type": "add",
                    "left": {"type": "symbol", "name": "x"},
                    "right": {"type": "number", "value": 1},
                },
                "right": {"type": "number", "value": 2},
            },
        )

    def test_reject_unbalanced_parentheses_missing_close(self) -> None:
        with self.assertRaises(ExpressionParseError) as ctx:
            parse_expression("(x + 1")
        self.assertEqual(ctx.exception.code, "UNBALANCED_PARENTHESES")

    def test_reject_unbalanced_parentheses_missing_open(self) -> None:
        with self.assertRaises(ExpressionParseError) as ctx:
            parse_expression("x + 1)")
        self.assertEqual(ctx.exception.code, "UNBALANCED_PARENTHESES")

    def test_reject_unsupported_function(self) -> None:
        with self.assertRaises(ExpressionParseError) as ctx:
            parse_expression("sin(x)")
        self.assertEqual(ctx.exception.code, "UNSUPPORTED_FUNCTION")

    def test_reject_function_like_sin(self) -> None:
        result = analyze_expression("sin(x)")
        self.assertEqual(result["status"], "unsupported_expression")

    def test_reject_unknown_characters(self) -> None:
        with self.assertRaises(ExpressionParseError) as ctx:
            parse_expression("2*x; import os")
        self.assertEqual(ctx.exception.code, "UNSUPPORTED_CHARACTER")

    def test_analyze_expression_success(self) -> None:
        result = analyze_expression("2*x + 0")
        self.assertEqual(result["status"], "parsed")
        self.assertEqual(result["expression"]["type"], "add")
        self.assertEqual(result["normalized_string"], "2 * x + 0")
        self.assertIn("component_versions", result)
        self.assertTrue(any(v.get("component_id") == "expression_tree_mvp" and v.get("version") == "v1" for v in result["component_versions"]))
        self.assertTrue(
            any(
                v.get("component_id") == "expression_parser_parentheses" and v.get("version") == "v2"
                for v in result["component_versions"]
            )
        )
        self.assertEqual([step.get("step") for step in result["trace"]], ["component_version", "tokenize", "parse", "serialize"])
        self.assertTrue(
            any(
                step.get("step") == "component_version"
                and step.get("component_id") == "expression_parser_parentheses"
                and step.get("version") == "v2"
                for step in result["trace"]
                if isinstance(step, dict)
            )
        )

    def test_analyze_expression_invalid_input(self) -> None:
        result = analyze_expression("sin(x)")
        self.assertEqual(result["status"], "unsupported_expression")
        self.assertIsNone(result["expression"])
        self.assertIsNone(result["normalized_string"])
        self.assertEqual(result["trace"][0].get("step"), "component_version")
        self.assertEqual(result["trace"][1].get("step"), "tokenize")
        self.assertEqual(result["trace"][1].get("status"), "error")

    def test_parser_version_is_v2_after_parentheses_support(self) -> None:
        result = analyze_expression("(x + 1) ^ 2")
        self.assertEqual(result["status"], "parsed")
        self.assertTrue(
            any(
                v.get("component_id") == "expression_parser_parentheses" and v.get("version") == "v2"
                for v in result.get("component_versions", [])
            )
        )


if __name__ == "__main__":
    unittest.main()
