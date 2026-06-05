import json
import subprocess
import sys
import unittest
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory

from bruce.rational_arithmetic import (
    evaluate_rational_expression,
    parse_rational_value,
    rational_to_string,
)


class TestRationalArithmetic(unittest.TestCase):
    def test_parse_rational_value_decimal_exact(self) -> None:
        self.assertEqual(parse_rational_value("0.1"), Fraction(1, 10))

    def test_rational_to_string(self) -> None:
        self.assertEqual(rational_to_string(Fraction(5, 6)), "5/6")
        self.assertEqual(rational_to_string(Fraction(2, 1)), "2")
        self.assertEqual(rational_to_string(Fraction(-3, 4)), "-3/4")
        self.assertEqual(rational_to_string(Fraction(0, 1)), "0")

    def test_add_fractions(self) -> None:
        self.assertSolved("1/2 + 1/3", "5/6")

    def test_subtract_fractions(self) -> None:
        self.assertSolved("3/4 - 1/4", "1/2")

    def test_multiply_fractions(self) -> None:
        self.assertSolved("2/3 * 9/4", "3/2")

    def test_divide_integers(self) -> None:
        self.assertSolved("1 / 2", "1/2")

    def test_fraction_normalizes_to_integer(self) -> None:
        self.assertSolved("10/5", "2")

    def test_unary_minus_fraction(self) -> None:
        self.assertSolved("-1/2 + 1/4", "-1/4")

    def test_decimal_addition_is_exact(self) -> None:
        self.assertSolved("0.1 + 0.2", "3/10")

    def test_parentheses(self) -> None:
        self.assertSolved("(1/2 + 1/3) * 6", "5")

    def test_decimal_comma_mixed_with_fraction(self) -> None:
        self.assertSolved("1,5 + 1/2", "2")

    def test_scientific_notation_mixed_with_fraction(self) -> None:
        self.assertSolved("1e-3 + 2/3", "2003/3000")

    def test_double_unary_minus_fraction(self) -> None:
        self.assertSolved("--1/2", "1/2")

    def test_power_is_unsupported(self) -> None:
        result = evaluate_rational_expression("2^3")
        self.assertEqual(result["status"], "unsupported_expression")
        self.assertIsNone(result["result"])
        self.assertEqual(result["error"]["code"], "UNSUPPORTED_EXPRESSION")

    def test_double_slash_safe_shutdown(self) -> None:
        result = evaluate_rational_expression("1//2")
        self.assertIn(result["status"], {"invalid_input", "unsupported_expression"})
        self.assertIsNone(result["result"])
        self.assertIn(result["error"]["code"], {"EXPRESSION_INVALID", "UNSUPPORTED_EXPRESSION"})
        self.assertEqual(result["trace_meta"]["status"], "safe_shutdown")

    def test_division_by_zero_safe_shutdown(self) -> None:
        result = evaluate_rational_expression("1 / 0")
        self.assertEqual(result["status"], "invalid_input")
        self.assertIsNone(result["result"])
        self.assertEqual(result["error"]["code"], "DIVISION_BY_ZERO")
        self.assertEqual(result["trace_meta"]["status"], "safe_shutdown")
        self.assertEqual(result["trace_meta"]["safe_shutdown_reason"], "DIVISION_BY_ZERO")

    def test_symbol_is_unsupported(self) -> None:
        result = evaluate_rational_expression("x + 1/2")
        self.assertEqual(result["status"], "unsupported_expression")
        self.assertIsNone(result["result"])
        self.assertEqual(result["error"]["code"], "UNSUPPORTED_EXPRESSION")

    def test_empty_input_is_invalid(self) -> None:
        result = evaluate_rational_expression("")
        self.assertEqual(result["status"], "invalid_input")
        self.assertIsNone(result["result"])
        self.assertEqual(result["error"]["code"], "EMPTY_EXPRESSION")

    def test_cli_exact_text_output(self) -> None:
        result = _run_cli(["1/2 + 1/3", "--exact"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("BRUCE Rational Arithmetic", result.stdout)
        self.assertIn("Status: solved", result.stdout)
        self.assertIn("Result: 5/6", result.stdout)
        self.assertIn("Claim scope: exact_rational_arithmetic_mvp", result.stdout)

    def test_cli_rational_json_output_and_trace_persistence(self) -> None:
        with TemporaryDirectory() as tmp:
            trace_root = Path(tmp) / "traces"
            result = _run_cli(
                [
                    "0.1 + 0.2",
                    "--rational",
                    "--output-format",
                    "json",
                    "--trace-root",
                    str(trace_root),
                ]
            )
            self.assertEqual(result.returncode, 0, msg=result.stderr)
            data = json.loads(result.stdout)
            self.assertEqual(data["status"], "solved")
            self.assertEqual(data["result"]["text"], "3/10")
            self.assertEqual(data["trace_meta"]["pipeline"], "rational_arithmetic")
            self.assertTrue(Path(data["persisted_trace_path"]).exists())

    def assertSolved(self, expression: str, expected_text: str) -> None:
        result = evaluate_rational_expression(expression)
        self.assertEqual(result["status"], "solved")
        self.assertEqual(result["result"]["text"], expected_text)
        self.assertEqual(result["verification"]["status"], "exact_fraction_arithmetic")
        self.assertEqual(result["claim_scope"], "exact_rational_arithmetic_mvp")
        self.assertEqual(
            [step["step"] for step in result["trace"]],
            ["tokenize", "to_rpn", "evaluate_rational", "normalize_result"],
        )


def _run_cli(args: list[str]) -> subprocess.CompletedProcess[str]:
    repo_root = Path(__file__).resolve().parent.parent
    return subprocess.run(
        [sys.executable, "-m", "bruce", *args],
        cwd=repo_root,
        capture_output=True,
        text=True,
        timeout=10,
    )


if __name__ == "__main__":
    unittest.main()
