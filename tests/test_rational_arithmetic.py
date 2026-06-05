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

    def test_power_integer_exponent(self) -> None:
        self.assertSolved("2^3", "8")

    def test_power_fraction_base(self) -> None:
        self.assertSolved("(1/2)^2", "1/4")

    def test_power_negative_exponent(self) -> None:
        self.assertSolved("2^-3", "1/8")

    def test_zero_negative_power_is_rejected(self) -> None:
        result = evaluate_rational_expression("0^-1")
        self.assertEqual(result["status"], "invalid_input")
        self.assertIsNone(result["result"])
        self.assertEqual(result["error"]["code"], "DIVISION_BY_ZERO")
        self.assertSafeShutdownTrace(result, "DIVISION_BY_ZERO")

    def test_power_exponent_limit_is_rejected(self) -> None:
        result = evaluate_rational_expression("2^1000")
        self.assertEqual(result["status"], "unsupported_expression")
        self.assertIsNone(result["result"])
        self.assertEqual(result["error"]["code"], "POWER_RESULT_TOO_LARGE")
        self.assertSafeShutdownTrace(result, "POWER_RESULT_TOO_LARGE")

    def test_sqrt_integer_exact(self) -> None:
        self.assertSolved("sqrt(4)", "2")

    def test_sqrt_fraction_exact(self) -> None:
        self.assertSolved("sqrt(4/9)", "2/3")

    def test_root_exact(self) -> None:
        self.assertSolved("root(8,3)", "2")

    def test_sqrt_not_exact_is_rejected(self) -> None:
        result = evaluate_rational_expression("sqrt(2)")
        self.assertEqual(result["status"], "unsupported_expression")
        self.assertIsNone(result["result"])
        self.assertEqual(result["error"]["code"], "ROOT_NOT_EXACT")
        self.assertSafeShutdownTrace(result, "ROOT_NOT_EXACT")

    def test_sqrt_negative_is_rejected(self) -> None:
        result = evaluate_rational_expression("sqrt(-1)")
        self.assertEqual(result["status"], "unsupported_expression")
        self.assertIsNone(result["result"])
        self.assertEqual(result["error"]["code"], "ROOT_NEGATIVE_UNSUPPORTED")
        self.assertSafeShutdownTrace(result, "ROOT_NEGATIVE_UNSUPPORTED")

    def test_root_degree_non_integer_is_rejected(self) -> None:
        result = evaluate_rational_expression("root(8,3/2)")
        self.assertEqual(result["status"], "unsupported_expression")
        self.assertIsNone(result["result"])
        self.assertEqual(result["error"]["code"], "ROOT_DEGREE_UNSUPPORTED")
        self.assertSafeShutdownTrace(result, "ROOT_DEGREE_UNSUPPORTED")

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

    def test_trace_required_fields_on_success(self) -> None:
        result = evaluate_rational_expression("sqrt(4/9)")
        self.assertEqual(result["status"], "solved")
        trace = result["trace_meta"]
        for field in [
            "trace_id",
            "timestamp",
            "trace_schema_version",
            "pipeline",
            "mode",
            "status",
            "input",
            "normalized_input",
            "claim_scope",
            "verification",
            "steps",
            "component_versions",
            "proof_steps",
        ]:
            self.assertIn(field, trace)
        self.assertEqual(trace["status"], "solved")
        self.assertEqual(trace["verification"]["status"], "exact_fraction_arithmetic")

    def test_trace_required_fields_on_safe_shutdown(self) -> None:
        result = evaluate_rational_expression("sqrt(2)")
        trace = result["trace_meta"]
        for field in [
            "trace_id",
            "timestamp",
            "trace_schema_version",
            "pipeline",
            "mode",
            "status",
            "input",
            "normalized_input",
            "claim_scope",
            "verification",
            "failed_at",
            "safe_shutdown_reason",
            "error",
            "result",
        ]:
            self.assertIn(field, trace)
        self.assertEqual(trace["status"], "safe_shutdown")
        self.assertEqual(trace["claim_scope"], "no_claim_safe_shutdown")
        self.assertEqual(trace["verification"]["status"], "not_reached")
        self.assertIsNone(trace["result"])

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
            persisted = Path(data["persisted_trace_path"])
            self.assertTrue(persisted.exists())
            persisted_trace = json.loads(persisted.read_text(encoding="utf-8"))
            self.assertEqual(persisted_trace["trace_id"], data["trace_meta"]["trace_id"])
            self.assertEqual(persisted_trace["status"], data["trace_meta"]["status"])
            self.assertEqual(persisted_trace["trace_schema_version"], data["trace_meta"]["trace_schema_version"])

    def test_cli_rational_power_json_output(self) -> None:
        result = _run_cli(["2^-3", "--exact", "--output-format", "json"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["status"], "solved")
        self.assertEqual(data["result"]["text"], "1/8")

    def test_cli_rational_root_json_output(self) -> None:
        result = _run_cli(["root(8,3)", "--exact", "--output-format", "json"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["status"], "solved")
        self.assertEqual(data["result"]["text"], "2")

    def test_cli_rational_root_not_exact_json_output(self) -> None:
        result = _run_cli(["sqrt(2)", "--exact", "--output-format", "json"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["status"], "unsupported_expression")
        self.assertEqual(data["error"]["code"], "ROOT_NOT_EXACT")
        self.assertEqual(data["claim_scope"], "no_claim_safe_shutdown")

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
        self.assertIn("proof_steps", result)
        self.assertIn("component_versions", result)
        self.assertIs(result["canonical_trace"], result["trace_meta"])

    def assertSafeShutdownTrace(self, result: dict, expected_code: str) -> None:
        trace = result["trace_meta"]
        self.assertEqual(trace["status"], "safe_shutdown")
        self.assertEqual(trace["failed_at"], "evaluate_rational")
        self.assertEqual(trace["safe_shutdown_reason"], expected_code)
        self.assertEqual(trace["error"]["code"], expected_code)
        self.assertEqual(trace["verification"]["status"], "not_reached")
        self.assertEqual(trace["claim_scope"], "no_claim_safe_shutdown")
        self.assertIsNone(trace["result"])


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
