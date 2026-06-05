from __future__ import annotations

import ast
import json
import operator
import time
import unittest
from fractions import Fraction
from typing import Any

from bruce.core import BruceCore


MATH_BENCHMARK_EXPRESSIONS = [
    "2 + 3",
    "9 - 14",
    "7 * 8",
    "144 / 12",
    "17 + 38",
    "91 - 47",
    "13 * 19",
    "256 / 8",
    "-5 + 12",
    "3.5 + 2.75",
    "(2 + 3) * 4",
    "18 / (3 + 3)",
    "50 - 6 * 7",
    "(12 + 8) / 5",
    "4 * (9 - 2)",
    "100 / (2 * 5)",
    "(7 + 5) * (9 - 6)",
    "3 * 4 + 5 * 6",
    "(30 - 12) / 3 + 8",
    "2.5 * 4 + 1.25",
    "-3 * (4 + 5)",
    "(-8 + 20) / 4",
    "6 * -7 + 50",
    "-(3 + 4) * 2",
    "(-5) * (-6) + 10",
    "(15 - 30) / 3",
    "-18 / (2 + 1)",
    "(2 - 9) * (3 - 10)",
    "-(-5) + 3",
    "+(2 + 3) * -4",
    "1.2 + 3.45 - 0.65",
    "2.5 * 3.2",
    "10.5 / 2.1",
    "(0.75 + 0.25) * 16",
    "5.5 * (2.2 + 3.8)",
    "100.0 / 0.25",
    "(7.5 - 2.5) / 0.5",
    "3.333 + 6.667",
    "(12.5 * 4) - (7.25 + 2.75)",
    "1e3 + 2e2",
    "(2 + 3) * (4 + 5)",
    "((2 + 3) * 4) - 7",
    "(100 - (5 * 6)) / 7",
    "((8 + 12) / 5) * (9 - 3)",
    "(3 * (4 + 5) - 6) / 3",
    "((1 + 2 + 3) * (4 + 5)) / 6",
    "(50 / (2 + 3)) + (7 * 8)",
    "((9 - 4) * (12 + 8)) / 10",
    "(2 * (3 * (4 * 5)))",
    "(((100 / 4) - 5) * 3)",
    "123 + 456 * 7",
    "(987 - 654) * 3",
    "12345 / 15",
    "(2026 - 1999) * (88 - 73)",
    "314 * 159 - 265",
    "(9999 + 1) / 125",
    "(4096 / 64) * (81 / 9)",
    "(777 - 333) / (12 - 9)",
    "1234 * 56 - 7890",
    "(98765 - 43210) / 5",
    "(12 + 34 - 5) * (6 + 7)",
    "(123 - 45) * (67 - 8)",
    "((345 + 655) / 20) * 13",
    "(999 - (111 * 3)) / 2",
    "(48 / 6) * (35 / 5) * (21 / 3)",
    "((1000 - 250) / 25) + ((81 - 9) / 8)",
    "(123456 / 64) - (789 / 3)",
    "(2 * 3 * 5 * 7 * 11) - 1",
    "(9876 / 12) + (5432 / 8)",
    "((13579 - 2468) * 3) / 9",
    "1e6 / 1e3 + 2.5e2",
    "(3.14 * 1000) / 10",
    "(6.022e3 / 2) + 9.81",
    "(1.5e4 - 2.5e3) / 5",
    "((7.2e2 / 9) * 3.5) - 40",
    "(0.0005 * 2000000) + 17",
    "(1e-3 + 2e-3) * 1000000",
    "((9.99e2 + 1) / 10) * 3",
    "(2.9979e4 / 3) - 9993",
    "((1.25e2 * 8) / 4) + 0.75",
    "((12 + 3) * (45 - 6) / 3) + (84 / 7)",
    "(1000 - ((25 * 16) + (12 * 13))) / 4",
    "((7 * 8 * 9) - (6 * 5 * 4)) / 12",
    "(((2 + 3) * (4 + 5)) - ((6 + 7) * 2)) / 19",
    "(12345 - (67 * 89)) + (4321 / 7)",
    "((1.5 + 2.5) * (3.5 + 4.5)) / 0.25",
    "(999999 / 3) - (888888 / 4) + (777777 / 7)",
    "((31415 + 9265) / 5) * ((27 - 9) / 3)",
    "(1e5 + 2e4 - 3e3 + 4e2 - 5e1) / 10",
    "((((123456789 * 9) + 987654321) / 3) - 111111111)",
    "(((((2 + 3) * 5) - 7) * 11) + 13) / 2",
    "((987654321 - 123456789) / 9) + (111111111 / 3)",
    "(((1e8 / 2.5e2) + (3.6e5 / 9)) - (7.5e3 * 4))",
    "((((42 * 17) - (13 * 29)) + (144 / 12)) * (5 + 3))",
    "(((((1000 / 8) + 75) * 4) - 250) / 3)",
    "(((99991 - 12345) * (77 - 12)) / 5) - 4321",
    "((((0.333 + 0.667) * 12345) - 6789) / 3)",
    "((123456789012345 * 9) - 1111111111111105)",
    "((((((3 + 5) * (7 + 11)) - (13 * 17)) / 5) + 19) * 23)",
    "(((1e12 / 1e6) * (2.5e3 - 499.5)) / 10)",
]


_BINARY_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
}
_UNARY_OPERATORS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}
_DIRECT_OPERATIONS = {"add", "subtract", "multiply", "divide"}


def _reference_expression(expression: str) -> int | float:
    tree = ast.parse(expression, mode="eval")
    result = _reference_node(tree.body)
    if result.denominator == 1:
        return result.numerator
    return float(result)


def _reference_node(node: ast.AST) -> Fraction:
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return Fraction(str(node.value))
    if isinstance(node, ast.BinOp) and type(node.op) in _BINARY_OPERATORS:
        left = _reference_node(node.left)
        right = _reference_node(node.right)
        return _BINARY_OPERATORS[type(node.op)](left, right)
    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPERATORS:
        return _UNARY_OPERATORS[type(node.op)](_reference_node(node.operand))
    raise ValueError(f"Unsupported reference expression node: {ast.dump(node)}")


def _values_match(actual: Any, expected: int | float) -> bool:
    if isinstance(actual, bool) or not isinstance(actual, (int, float)):
        return False
    if isinstance(expected, float) or isinstance(actual, float):
        return abs(float(actual) - float(expected)) <= 1e-9
    return actual == expected


class TestMathBenchmark100(unittest.TestCase):
    def test_math_benchmark_100(self) -> None:
        self.assertEqual(len(MATH_BENCHMARK_EXPRESSIONS), 100)

        core = BruceCore()
        failures: list[dict[str, Any]] = []
        timings: list[tuple[int, str, float]] = []
        killer_passed: list[int] = []

        for case_id, expression in enumerate(MATH_BENCHMARK_EXPRESSIONS, start=1):
            query = f"Was ist {expression}?"
            expected = _reference_expression(expression)
            started = time.perf_counter()
            processed = core.process(query)
            elapsed = time.perf_counter() - started

            trace = processed.trace
            actual = trace.get("result")
            timings.append((case_id, query, elapsed))

            checks = {
                "process_status_success": trace.get("status") == "success",
                "result_matches_reference": _values_match(actual, expected),
                "trace_status_success": trace.get("status") == "success",
                "trace_id_present": bool(trace.get("trace_id")),
                "operation_supported": trace.get("operation") in (_DIRECT_OPERATIONS | {"expression_eval"}),
            }
            if all(checks.values()) and case_id >= 91:
                killer_passed.append(case_id)
                continue
            if all(checks.values()):
                continue

            failures.append(
                {
                    "case_id": case_id,
                    "input": query,
                    "expected": expected,
                    "actual": actual,
                    "trace_status": trace.get("status"),
                    "error_code": trace.get("error_code"),
                    "failed_at": trace.get("failed_at"),
                    "operation": trace.get("operation"),
                    "trace_id": trace.get("trace_id"),
                    "failed_checks": [name for name, passed in checks.items() if not passed],
                    "elapsed_seconds": round(elapsed, 9),
                }
            )

        slowest_case_id, slowest_input, slowest_elapsed = max(timings, key=lambda item: item[2])
        average_elapsed = sum(item[2] for item in timings) / len(timings)

        summary = {
            "passed": len(MATH_BENCHMARK_EXPRESSIONS) - len(failures),
            "failed": len(failures),
            "slowest_case": {
                "case_id": slowest_case_id,
                "input": slowest_input,
                "elapsed_seconds": round(slowest_elapsed, 9),
            },
            "average_elapsed_seconds": round(average_elapsed, 9),
            "killer_cases_passed": len(killer_passed) == 10,
            "failures": failures,
        }
        self.assertFalse(failures, json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    unittest.main()
