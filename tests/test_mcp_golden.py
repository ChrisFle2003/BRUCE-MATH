import json
import unittest
from pathlib import Path

from bruce.mcp_adapter import (
    bruce_analyze_sequence,
    bruce_generate_range,
    bruce_optimize_expression,
)
from bruce.mcp_server import BruceMCPServer


class TestBruceMCPGoldenSet(unittest.TestCase):
    def test_golden_arithmetic_sequence_5_step(self) -> None:
        result = bruce_analyze_sequence({"sequence": [5, 10, 15, 20], "next_values": 3})

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["pattern"], "arithmetische Folge")
        self.assertEqual(result["rule"], "+5")
        self.assertEqual(result["next_values"], [25, 30, 35])
        self.assertEqual(result["analysis"]["pattern_type"], "arithmetic")

    def test_golden_square_numbers(self) -> None:
        result = bruce_analyze_sequence({"sequence": [1, 4, 9, 16, 25], "next_values": 3})

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["pattern"], "Quadratzahlen")
        self.assertEqual(result["rule"], "n^2")
        self.assertEqual(result["next_values"], [36, 49, 64])
        self.assertEqual(result["analysis"]["pattern_type"], "quadratic")

    def test_golden_falling_arithmetic_sequence_5_step(self) -> None:
        result = bruce_analyze_sequence({"sequence": [20, 15, 10, 5], "next_values": 3})

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["pattern"], "arithmetische Folge")
        self.assertEqual(result["rule"], "-5")
        self.assertEqual(result["next_values"], [0, -5, -10])
        self.assertEqual(result["analysis"]["pattern_type"], "arithmetic")

    def test_golden_falling_arithmetic_sequence_2_step(self) -> None:
        result = bruce_analyze_sequence({"sequence": [10, 8, 6, 4], "next_values": 3})

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["pattern"], "arithmetische Folge")
        self.assertEqual(result["rule"], "-2")
        self.assertEqual(result["next_values"], [2, 0, -2])
        self.assertEqual(result["analysis"]["pattern_type"], "arithmetic")

    def test_golden_constant_arithmetic_rule_format(self) -> None:
        result = bruce_analyze_sequence({"sequence": [4, 4, 4, 4], "next_values": 3})

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["rule"], "+0")

    def test_golden_inclusive_range_even_numbers(self) -> None:
        result = bruce_generate_range({"start": 2, "stop": 20, "step": 2})

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["start"], 2)
        self.assertEqual(result["stop"], 20)
        self.assertEqual(result["step"], 2)
        self.assertEqual(result["values"], [2, 4, 6, 8, 10, 12, 14, 16, 18, 20])
        self.assertTrue(result["trace_id"].startswith("TRACE-"))
        self.assertEqual(result["trace"]["pipeline"], "mcp_generate_range")

    def test_golden_geometric_sequence_ratio_3(self) -> None:
        result = bruce_analyze_sequence({"sequence": [3, 9, 27, 81], "next_values": 3})

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["pattern"], "geometrische Folge")
        self.assertEqual(result["rule"], "*3")
        self.assertEqual(result["next_values"], [243, 729, 2187])
        self.assertEqual(result["analysis"]["pattern_type"], "geometric")

    def test_golden_repeated_addition_optimization(self) -> None:
        result = bruce_optimize_expression({"expression": "2 + 2 + 2 + 2 + 2"})

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["optimized_form"], "5 * 2")
        self.assertEqual(result["result"], 10)
        self.assertEqual(result["rule"], "repeated_addition_to_multiplication")

    def test_golden_decimal_repeated_addition_optimization(self) -> None:
        result = bruce_optimize_expression({"expression": "2.5 + 2.5 + 2.5"})

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["optimized_form"], "3 * 2.5")
        self.assertEqual(result["result"], 7.5)

    def test_golden_negative_repeated_addition_optimization(self) -> None:
        result = bruce_optimize_expression({"expression": "-2 + -2 + -2"})

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["optimized_form"], "3 * -2")
        self.assertEqual(result["result"], -6)

    def test_golden_tools_are_registered_on_mcp_server(self) -> None:
        server = BruceMCPServer(trace_root=Path("traces"))
        response = server.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})

        self.assertIsNotNone(response)
        assert response is not None
        tool_names = {tool["name"] for tool in response["result"]["tools"]}
        self.assertIn("bruce_analyze_sequence", tool_names)
        self.assertIn("bruce_generate_range", tool_names)
        self.assertIn("bruce_optimize_expression", tool_names)

    def test_invalid_sequence_payloads_are_rejected(self) -> None:
        cases = [
            ({}, "sequence must be a list"),
            ({"sequence": "5,10,15"}, "sequence must be a list"),
            ({"sequence": []}, "sequence must contain at least 2 values"),
            ({"sequence": [1]}, "sequence must contain at least 2 values"),
            ({"sequence": [1, "x", 3]}, "sequence values must be integers or floats"),
            ({"sequence": [1, True, 3]}, "sequence values must not be booleans"),
            ({"sequence": [1, None, 3]}, "sequence values must be integers or floats"),
            ({"sequence": [5, 10, 15], "next_values": True}, "next_values must be an integer between 0 and 50"),
            ({"sequence": [5, 10, 15], "next_values": 51}, "next_values must be an integer between 0 and 50"),
            ({"sequence": [5, 10, 15], "max_patterns": 51}, "max_patterns must be an integer between 1 and 50"),
            ({"sequence": [5, 10, 15], "extra": "x"}, "unknown field: extra"),
        ]

        for payload, expected_error in cases:
            with self.subTest(payload=payload):
                result = bruce_analyze_sequence(payload)
                self.assertEqual(result["status"], "invalid_request")
                self.assertIn(expected_error, result["errors"])

    def test_bool_sequence_value_reports_only_bool_error(self) -> None:
        result = bruce_analyze_sequence({"sequence": [1, True, 3]})

        self.assertEqual(result["status"], "invalid_request")
        self.assertIn("sequence values must not be booleans", result["errors"])
        self.assertNotIn("sequence values must be integers or floats", result["errors"])

    def test_invalid_range_payloads_are_rejected(self) -> None:
        cases = [
            ({"start": 2, "stop": 20, "step": 0}, "step must not be zero"),
            ({"start": 20, "stop": 2, "step": 2}, "positive step requires start <= stop"),
            ({"start": 2, "stop": 20, "step": -2}, "negative step requires start >= stop"),
            ({"start": True, "stop": 20, "step": 2}, "start must be an integer"),
            ({"start": 2, "stop": 20, "step": 2, "extra": "x"}, "unknown field: extra"),
            ({"start": 1, "stop": 1001, "step": 1}, "range would generate more than 1000 values"),
            ({"start": 1001, "stop": 1, "step": -1}, "range would generate more than 1000 values"),
            ({"start": 0, "stop": 2000, "step": 2}, "range would generate more than 1000 values"),
        ]

        for payload, expected_error in cases:
            with self.subTest(payload=payload):
                result = bruce_generate_range(payload)
                self.assertEqual(result["status"], "invalid_request")
                self.assertIn(expected_error, result["errors"])

    def test_range_allows_exactly_maximum_values_positive_step(self) -> None:
        result = bruce_generate_range({"start": 1, "stop": 1000, "step": 1})

        self.assertEqual(result["status"], "success")
        self.assertEqual(len(result["values"]), 1000)
        self.assertEqual(result["values"][0], 1)
        self.assertEqual(result["values"][-1], 1000)

    def test_range_allows_exactly_maximum_values_negative_step(self) -> None:
        result = bruce_generate_range({"start": 1000, "stop": 1, "step": -1})

        self.assertEqual(result["status"], "success")
        self.assertEqual(len(result["values"]), 1000)
        self.assertEqual(result["values"][0], 1000)
        self.assertEqual(result["values"][-1], 1)

    def test_invalid_expression_optimization_payloads_are_rejected(self) -> None:
        cases = [
            ({"expression": "2 + 3 + 2"}, "expression must be a repeated addition of one numeric value"),
            ({"expression": ""}, "expression must be a non-empty string"),
            ({"expression": "2 + 2", "extra": "x"}, "unknown field: extra"),
        ]

        for payload, expected_error in cases:
            with self.subTest(payload=payload):
                result = bruce_optimize_expression(payload)
                self.assertEqual(result["status"], "invalid_request")
                self.assertIn(expected_error, result["errors"])

    def test_tools_call_analyze_sequence_returns_stable_jsonrpc_response(self) -> None:
        payload = self._call_tool(
            "bruce_analyze_sequence",
            {"sequence": [20, 15, 10, 5], "next_values": 3},
        )

        self.assertEqual(payload["status"], "success")
        self.assertEqual(payload["pattern"], "arithmetische Folge")
        self.assertEqual(payload["rule"], "-5")
        self.assertEqual(payload["next_values"], [0, -5, -10])

    def test_tools_call_generate_range_returns_stable_jsonrpc_response(self) -> None:
        payload = self._call_tool(
            "bruce_generate_range",
            {"start": 2, "stop": 20, "step": 2},
        )

        self.assertEqual(payload["status"], "success")
        self.assertEqual(payload["values"], [2, 4, 6, 8, 10, 12, 14, 16, 18, 20])

    def test_tools_call_optimize_expression_returns_stable_jsonrpc_response(self) -> None:
        payload = self._call_tool(
            "bruce_optimize_expression",
            {"expression": "2 + 2 + 2 + 2 + 2"},
        )

        self.assertEqual(payload["status"], "success")
        self.assertEqual(payload["optimized_form"], "5 * 2")
        self.assertEqual(payload["result"], 10)

    def _call_tool(self, name: str, arguments: dict[str, object]) -> dict[str, object]:
        server = BruceMCPServer(trace_root=Path("traces"))
        response = server.handle(
            {
                "jsonrpc": "2.0",
                "id": 7,
                "method": "tools/call",
                "params": {"name": name, "arguments": arguments},
            }
        )

        self.assertIsNotNone(response)
        assert response is not None
        self.assertEqual(response["jsonrpc"], "2.0")
        self.assertEqual(response["id"], 7)
        self.assertNotIn("error", response)
        content = response["result"]["content"]
        self.assertEqual(content[0]["type"], "text")
        self.assertFalse(response["result"]["isError"])
        payload = json.loads(content[0]["text"])
        self.assertIsInstance(payload, dict)
        return payload


if __name__ == "__main__":
    unittest.main()
