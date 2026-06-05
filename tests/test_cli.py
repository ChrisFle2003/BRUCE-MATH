import json
import re
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory


class TestBruceCLI(unittest.TestCase):
    def test_cli_rejects_conflicting_modes(self) -> None:
        result = _run_cli(["Was ist 1 plus 1?", "--list-traces"])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Nutze --list-traces ohne query", result.stderr)

    def test_cli_rejects_conflicting_modes_en(self) -> None:
        result = _run_cli(["What is 1 plus 1?", "--list-traces", "--lang", "en"])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Use --list-traces without query", result.stderr)

    def test_cli_help_default_de(self) -> None:
        result = _run_cli(["--help"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("BRUCE-CORE minimales CLI", result.stdout)
        self.assertIn("Nutzeranfrage", result.stdout)
        self.assertIn("Verwendung:", result.stdout)
        self.assertIn("Optionen:", result.stdout)

    def test_cli_help_en(self) -> None:
        result = _run_cli(["--help", "--lang", "en"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("BRUCE-CORE minimal CLI", result.stdout)
        self.assertIn("User query", result.stdout)
        self.assertIn("usage:", result.stdout)
        self.assertIn("options:", result.stdout)

    def test_cli_version_de(self) -> None:
        result = _run_cli(["--version"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("BRUCE-CORE Version: 0.1.0", result.stdout)
        self.assertIn("Unterstuetzte Sprachen: de,en", result.stdout)

    def test_cli_version_en(self) -> None:
        result = _run_cli(["--version", "--lang", "en"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("BRUCE-CORE Version: 0.1.0", result.stdout)
        self.assertIn("Supported languages: de,en", result.stdout)

    def test_cli_trace_lookup_roundtrip(self) -> None:
        with TemporaryDirectory() as tmp:
            trace_root = Path(tmp) / "traces"
            first = _run_cli(["Was ist 6 mal 7?", "--trace-root", str(trace_root)])
            self.assertEqual(first.returncode, 0, msg=first.stderr)

            match = re.search(r"(TRACE-\d{20}-[0-9a-f]{6})", first.stdout)
            self.assertIsNotNone(match)
            trace_id = match.group(1)

            lookup = _run_cli(["--trace-id", trace_id, "--trace-root", str(trace_root)])
            self.assertEqual(lookup.returncode, 0, msg=lookup.stderr)
            data = json.loads(lookup.stdout)
            self.assertEqual(data["trace_id"], trace_id)
            self.assertEqual(data["status"], "success")

    def test_cli_trace_not_found_en(self) -> None:
        result = _run_cli(["--trace-id", "TRACE-DOES-NOT-EXIST", "--lang", "en"])
        self.assertEqual(result.returncode, 1)
        self.assertIn("Trace not found: TRACE-DOES-NOT-EXIST", result.stdout)

    def test_cli_list_traces_with_module_filter(self) -> None:
        with TemporaryDirectory() as tmp:
            trace_root = Path(tmp) / "traces"
            _run_cli(["Was ist 2 mal 5?", "--trace-root", str(trace_root)])
            _run_cli(["Was ist 2 plus 5?", "--trace-root", str(trace_root)])

            listed = _run_cli(
                [
                    "--list-traces",
                    "--trace-root",
                    str(trace_root),
                    "--module-id",
                    "MATH.ARITH.ADDITION.001",
                    "--limit",
                    "10",
                ]
            )
            self.assertEqual(listed.returncode, 0, msg=listed.stderr)
            records = json.loads(listed.stdout)
            self.assertTrue(len(records) >= 1)
            self.assertTrue(all(r.get("module_id") == "MATH.ARITH.ADDITION.001" for r in records))

    def test_cli_division(self) -> None:
        result = _run_cli(["Was ist 21 geteilt durch 3?"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("21 geteilt durch 3 ergibt 7.", result.stdout)

    def test_cli_expression(self) -> None:
        result = _run_cli(["Was ist (2 + 3) * 4?"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("(2 + 3) * 4 ergibt 20.", result.stdout)

    def test_cli_expression_unary_minus(self) -> None:
        result = _run_cli(["Was ist -3 + 5?"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("-3 plus 5 ergibt 2.", result.stdout)

    def test_cli_expression_unary_minus_after_multiply(self) -> None:
        result = _run_cli(["Was ist 5 * -2?"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("5 mal -2 ergibt -10.", result.stdout)

    def test_cli_expression_unary_plus_before_parentheses(self) -> None:
        result = _run_cli(["Was ist +(2 + 3) * 4?"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("+(2 + 3) * 4 ergibt 20.", result.stdout)

    def test_cli_scientific_notation_en(self) -> None:
        result = _run_cli(["What is 1e-3 + 2?"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("1e-3 plus 2 equals 2.001.", result.stdout)

    def test_cli_scientific_notation_uppercase_e_en(self) -> None:
        result = _run_cli(["What is 1E-3 + 2?"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("1e-3 plus 2 equals 2.001.", result.stdout)

    def test_cli_leading_decimal_point_en(self) -> None:
        result = _run_cli(["What is .5 + .25?"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn(".5 plus .25 equals 0.75.", result.stdout)

    def test_cli_decimal_style_comma(self) -> None:
        result = _run_cli(["Was ist 2,5 plus 1,25?", "--decimal-style", "comma"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("2,5 plus 1,25 ergibt 3,75.", result.stdout)

    def test_cli_decimal_style_auto_default_de(self) -> None:
        result = _run_cli(["Was ist 2,5 plus 1,25?"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("2,5 plus 1,25 ergibt 3,75.", result.stdout)

    def test_cli_decimal_style_auto_default_en(self) -> None:
        result = _run_cli(["What is 2.5 plus 1.25?"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("2.5 plus 1.25 equals 3.75.", result.stdout)

    def test_cli_english_output(self) -> None:
        result = _run_cli(["What is 17 times 38?"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("17 times 38 equals 646.", result.stdout)

    def test_cli_english_safe_shutdown(self) -> None:
        result = _run_cli(["What is 17 divided by 0?"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("I cannot answer this input safely", result.stdout)
        self.assertIn("Division by zero is not allowed.", result.stdout)

    def test_cli_goal_search_first(self) -> None:
        result = _run_cli(["rechne von 1 bis 15", "--goal-search", "--solution-policy", "first"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("BRUCE Goal Search", result.stdout)
        self.assertIn("Status: success", result.stdout)
        self.assertIn("Policy: first", result.stdout)

    def test_cli_goal_search_shortest(self) -> None:
        result = _run_cli(["rechne von 1 bis 15", "--goal-search", "--solution-policy", "shortest"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("BRUCE Goal Search", result.stdout)
        self.assertIn("Policy: shortest", result.stdout)

    def test_cli_goal_search_all_with_max_solutions(self) -> None:
        result = _run_cli(
            [
                "rechne von 1 bis 15",
                "--goal-search",
                "--solution-policy",
                "all",
                "--max-solutions",
                "5",
                "--max-steps",
                "2",
            ]
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("BRUCE Goal Search", result.stdout)
        self.assertIn("Policy: all_within_limits", result.stdout)
        self.assertIn("max_solutions = 5", result.stdout)

    def test_cli_goal_search_all_includes_two_step_multiply_solution_in_json(self) -> None:
        result = _run_cli(
            [
                "rechne von 1 bis 15",
                "--goal-search",
                "--solution-policy",
                "all",
                "--max-steps",
                "2",
                "--max-solutions",
                "20",
                "--output-format",
                "json",
            ]
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        solver_result = data.get("solver_result", {})
        self.assertEqual(solver_result.get("solution_policy"), "all_within_limits")
        rendered_solutions = []
        for solution in solver_result.get("solutions", []):
            if not isinstance(solution, dict):
                continue
            steps = solution.get("steps", [])
            if not isinstance(steps, list):
                continue
            rendered = "; ".join(step.get("expression", "") for step in steps if isinstance(step, dict))
            rendered_solutions.append(rendered)
        self.assertTrue(
            "1 * 3 = 3; 3 * 5 = 15" in rendered_solutions or "1 * 5 = 5; 5 * 3 = 15" in rendered_solutions
        )

    def test_cli_goal_search_json_output(self) -> None:
        with TemporaryDirectory() as tmp:
            trace_root = Path(tmp) / "traces"
            result = _run_cli(
                [
                    "rechne von 1 bis 15",
                    "--goal-search",
                    "--output-format",
                    "json",
                    "--trace-root",
                    str(trace_root),
                ]
            )
            self.assertEqual(result.returncode, 0, msg=result.stderr)
            data = json.loads(result.stdout)
            self.assertIn("status", data)
            self.assertIn("trace", data)
            self.assertIn("solver_result", data)
            self.assertIn("output", data)
            self.assertTrue(Path(data["persisted_trace_path"]).exists())

    def test_cli_goal_search_time_limit_conflict(self) -> None:
        result = _run_cli(
            [
                "rechne von 1 bis 15",
                "--goal-search",
                "--time-limit-seconds",
                "1",
                "--time-limit-minutes",
                "1",
            ]
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Nutze entweder --time-limit-seconds ODER --time-limit-minutes", result.stderr)

    def test_cli_sequence_text_output(self) -> None:
        result = _run_cli(["--sequence", "5,10,15,20,25,30"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("BRUCE Sequence Pattern", result.stdout)
        self.assertIn("Status: matched", result.stdout)
        self.assertIn("Pattern: arithmetic", result.stdout)
        self.assertIn("Formula: a_n = 5n", result.stdout)
        self.assertIn("arithmetic", result.stdout)
        self.assertIn("linear", result.stdout)
        self.assertIn("divisibility_pattern", result.stdout)
        self.assertIn("modulo_pattern", result.stdout)
        self.assertIn("35, 40, 45", result.stdout)
        self.assertIn("within_checked_pattern_classes_only", result.stdout)
        self.assertIn("does not claim this is the only possible explanation", result.stdout)

    def test_cli_sequence_space_separated(self) -> None:
        result = _run_cli(["--sequence", "5 10 15 20"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("arithmetic_sequence", result.stdout)

    def test_cli_sequence_semicolon_separated(self) -> None:
        result = _run_cli(["--sequence", "5;10;15;20"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("Status: matched", result.stdout)

    def test_cli_sequence_negative_values(self) -> None:
        result = _run_cli(["--sequence", "-5,-10,-15"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("arithmetic_sequence", result.stdout)

    def test_cli_sequence_json_output(self) -> None:
        with TemporaryDirectory() as tmp:
            trace_root = Path(tmp) / "traces"
            result = _run_cli(
                [
                    "--sequence",
                    "5,10,15,20",
                    "--output-format",
                    "json",
                    "--trace-root",
                    str(trace_root),
                ]
            )
            self.assertEqual(result.returncode, 0, msg=result.stderr)
            data = json.loads(result.stdout)
            self.assertEqual(data["status"], "matched")
            self.assertIn("matched_patterns", data)
            self.assertIn("trace", data)
            self.assertIn("trace_meta", data)
            self.assertIn("canonical_trace", data)
            self.assertIn("legacy_trace", data)
            self.assertEqual(data["trace_meta"]["pipeline"], "sequence_pattern")
            self.assertEqual(data["trace_meta"]["claim_scope"], "within_checked_pattern_classes_only")
            self.assertEqual(data["canonical_trace"]["trace_id"], data["trace_meta"]["trace_id"])
            self.assertTrue(Path(data["persisted_trace_path"]).exists())
            self.assertIn("component_versions", data)
            self.assertTrue(
                any(
                    item.get("component_id") == "sequence_pattern_v2" and item.get("version") == "v2"
                    for item in data.get("component_versions", [])
                    if isinstance(item, dict)
                )
            )

    def test_cli_sequence_next_values_option(self) -> None:
        result = _run_cli(["--sequence", "5,10,15", "--next-values", "5"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("20, 25, 30, 35, 40", result.stdout)

    def test_cli_sequence_empty_error_status(self) -> None:
        result = _run_cli(["--sequence", ""])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("Status: invalid_input", result.stdout)
        self.assertIn("SEQUENCE_EMPTY", result.stdout)

    def test_cli_sequence_too_short_error_status(self) -> None:
        result = _run_cli(["--sequence", "5"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("Status: invalid_input", result.stdout)
        self.assertIn("SEQUENCE_TOO_SHORT", result.stdout)

    def test_cli_sequence_parse_error_status(self) -> None:
        result = _run_cli(["--sequence", "5,zehn,15"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("Status: invalid_input", result.stdout)
        self.assertIn("SEQUENCE_PARSE_ERROR", result.stdout)

    def test_cli_sequence_invalid_json_has_safe_shutdown_trace(self) -> None:
        result = _run_cli(["--sequence", "5,zehn,15", "--output-format", "json"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["status"], "invalid_input")
        self.assertEqual(data["trace_meta"]["status"], "safe_shutdown")
        self.assertEqual(data["trace_meta"]["error"]["code"], "SEQUENCE_PARSE_ERROR")

    def test_cli_sequence_next_values_above_limit(self) -> None:
        result = _run_cli(["--sequence", "5,10,15", "--next-values", "51"])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Nutze --next-values als Integer zwischen 0 und 50.", result.stderr)

    def test_cli_sequence_conflict_with_query(self) -> None:
        result = _run_cli(["Was ist 17 mal 38?", "--sequence", "5,10,15"])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Nutze --sequence ohne zusaetzliches query-Argument.", result.stderr)

    def test_cli_sequence_conflict_with_goal_search(self) -> None:
        result = _run_cli(["rechne von 1 bis 15", "--goal-search", "--sequence", "5,10,15"])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Nutze --sequence nicht zusammen mit --goal-search.", result.stderr)

    def test_cli_simplify_text_output(self) -> None:
        result = _run_cli(["--simplify", "((x + 0) * 1) + 0"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("BRUCE Algebra Simplifier", result.stdout)
        self.assertIn("Status: simplified", result.stdout)
        self.assertIn("After: x", result.stdout)
        self.assertIn("additive_identity_right@v1", result.stdout)
        self.assertIn("multiplicative_identity_right@v1", result.stdout)

    def test_cli_simplify_query_shorthand_output(self) -> None:
        result = _run_cli(["x + 0", "--simplify"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("BRUCE Algebra Simplifier", result.stdout)
        self.assertIn("After: x", result.stdout)

    def test_cli_simplify_json_output(self) -> None:
        with TemporaryDirectory() as tmp:
            trace_root = Path(tmp) / "traces"
            result = _run_cli(
                [
                    "--simplify",
                    "x + 0",
                    "--output-format",
                    "json",
                    "--trace-root",
                    str(trace_root),
                ]
            )
            self.assertEqual(result.returncode, 0, msg=result.stderr)
            data = json.loads(result.stdout)
            self.assertEqual(data["status"], "simplified")
            self.assertEqual(data["after"], "x")
            self.assertIn("trace_meta", data)
            self.assertIn("canonical_trace", data)
            self.assertIn("legacy_trace", data)
            self.assertEqual(data["trace_meta"]["pipeline"], "algebra_simplifier")
            self.assertEqual(data["trace_meta"]["claim_scope"], "bounded_rewrite_profile_only")
            self.assertEqual(data["canonical_trace"]["trace_id"], data["trace_meta"]["trace_id"])
            self.assertTrue(Path(data["persisted_trace_path"]).exists())
            self.assertTrue(
                any(
                    item.get("component_id") == "algebra_simplifier_mvp" and item.get("version") == "v1"
                    for item in data.get("component_versions", [])
                    if isinstance(item, dict)
                )
            )

    def test_cli_simplify_unchanged(self) -> None:
        result = _run_cli(["--simplify", "x - 0"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("Status: unchanged", result.stdout)
        self.assertIn("After: x - 0", result.stdout)

    def test_cli_simplify_invalid_input_json(self) -> None:
        result = _run_cli(["--simplify", "sin(x)", "--output-format", "json"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["status"], "invalid_input")
        self.assertEqual(data["trace_meta"]["status"], "safe_shutdown")
        self.assertIsNotNone(data["trace_meta"]["error"])

    def test_cli_simplify_conflict_with_query(self) -> None:
        result = _run_cli(["Was ist 17 mal 38?", "--simplify", "x + 0"])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Nutze --simplify ohne zusaetzliches query-Argument.", result.stderr)

    def test_cli_simplify_conflict_with_goal_search(self) -> None:
        result = _run_cli(["--simplify", "x + 0", "--goal-search"])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Nutze --simplify nicht zusammen mit --goal-search.", result.stderr)

    def test_cli_simplify_conflict_with_sequence(self) -> None:
        result = _run_cli(["--simplify", "x + 0", "--sequence", "5,10,15"])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Nutze --simplify nicht zusammen mit --sequence.", result.stderr)

    def test_cli_simplify_negative_expression_is_not_option(self) -> None:
        result = _run_cli(["--simplify", "-x + 0", "--output-format", "json"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertIn(data["status"], {"invalid_input", "unchanged", "simplified"})

    def test_cli_linear_preview_text_output_does_not_solve(self) -> None:
        result = _run_cli(["x + 3 = 7", "--linear-preview"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("BRUCE Linear Equation Preview", result.stdout)
        self.assertIn("Status: recognized", result.stdout)
        self.assertIn("LHS: x + 3", result.stdout)
        self.assertIn("RHS: 7", result.stdout)
        self.assertIn("Variable: x", result.stdout)
        self.assertIn("Claim scope: linear_equation_recognition_mvp", result.stdout)
        self.assertIn("solving is not implemented in this sprint", result.stdout)
        self.assertNotIn("x =", result.stdout)

    def test_cli_linear_preview_json_output(self) -> None:
        result = _run_cli(["2*x + 3 = 7", "--linear-preview", "--output-format", "json"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["status"], "recognized")
        self.assertEqual(data["lhs"], "2*x + 3")
        self.assertEqual(data["rhs"], "7")
        self.assertIsNone(data["result"])
        self.assertEqual(data["trace_meta"]["mode"], "linear_equation_mvp")

    def test_cli_linear_preview_conflicts_with_exact(self) -> None:
        result = _run_cli(["x + 3 = 7", "--linear-preview", "--exact"])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Nutze --linear-preview nicht zusammen", result.stderr)

    def test_cli_linear_solve_text_output(self) -> None:
        result = _run_cli(["2*x + 3 = 7", "--linear-solve"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("BRUCE Linear Equation Solver", result.stdout)
        self.assertIn("Status: solved", result.stdout)
        self.assertIn("Result: x = 2", result.stdout)
        self.assertIn("Verification: verified_by_substitution", result.stdout)
        self.assertIn("Claim scope: linear_equation_solver_mvp", result.stdout)

    def test_cli_linear_solve_parenthesized_implicit_text_output(self) -> None:
        result = _run_cli(["2(x + 3) = 10", "--linear-solve"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("BRUCE Linear Equation Solver", result.stdout)
        self.assertIn("Status: solved", result.stdout)
        self.assertIn("Result: x = 2", result.stdout)
        self.assertIn("Verification: verified_by_substitution", result.stdout)

    def test_cli_linear_solve_implicit_coefficient_json_output(self) -> None:
        result = _run_cli(["2x + 3 = 7", "--linear-solve", "--output-format", "json"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["status"], "solved")
        self.assertEqual(data["result"]["value"]["text"], "2")
        self.assertEqual(data["verification"]["status"], "verified_by_substitution")
        self.assertIn("trace_meta", data)
        self.assertEqual(data["prepared_text"], "2*x+3 = 7")
        self.assertEqual(data["canonical_text"], "2*x + 3 = 7")
        self.assertEqual(data["lhs"]["prepared_text"], "2*x+3")
        self.assertEqual(data["lhs"]["canonical_text"], "2*x + 3")
        self.assertTrue(any(step.get("step") == "verify_by_substitution" for step in data["proof_steps"]))

    def test_cli_linear_solve_json_output(self) -> None:
        result = _run_cli(["2*x + 3 = 7", "--linear-solve", "--output-format", "json"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["status"], "solved")
        self.assertEqual(data["result"]["value"]["text"], "2")
        self.assertEqual(data["verification"]["status"], "verified_by_substitution")
        self.assertEqual(data["trace_meta"]["mode"], "linear_equation_solver_mvp")

    def test_cli_linear_solve_unsupported_text_output(self) -> None:
        result = _run_cli(["x(x + 1) = 2", "--linear-solve"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("Status: unsupported_expression", result.stdout)
        self.assertIn("Error: LINEAR_EQUATION_UNSUPPORTED_NONLINEAR_MULTIPLICATION", result.stdout)
        self.assertIn("Claim scope: no_claim_safe_shutdown", result.stdout)
        self.assertNotIn("Result: x =", result.stdout)

    def test_cli_linear_solve_no_solution_text_output(self) -> None:
        result = _run_cli(["x + 1 = x + 2", "--linear-solve"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("Status: no_solution", result.stdout)
        self.assertIn("Result: no solution", result.stdout)
        self.assertIn("Verification: contradiction_verified", result.stdout)

    def test_cli_linear_solve_infinite_solutions_text_output(self) -> None:
        result = _run_cli(["x + 1 = x + 1", "--linear-solve"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("Status: infinite_solutions", result.stdout)
        self.assertIn("Result: infinitely many solutions", result.stdout)
        self.assertIn("Verification: identity_verified", result.stdout)

    def test_cli_linear_solve_conflicts_with_preview(self) -> None:
        result = _run_cli(["x + 3 = 7", "--linear-solve", "--linear-preview"])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Nutze --linear-preview nicht zusammen", result.stderr)

    def test_cli_linear_solve_conflicts_with_exact(self) -> None:
        result = _run_cli(["x + 3 = 7", "--linear-solve", "--exact"])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Nutze --linear-solve nicht zusammen", result.stderr)

    def test_cli_quadratic_preview_text_output_does_not_solve(self) -> None:
        result = _run_cli(["x^2 + 3*x + 2 = 0", "--quadratic-preview"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("BRUCE Quadratic Equation Preview", result.stdout)
        self.assertIn("Status: recognized", result.stdout)
        self.assertIn("Classification: quadratic_candidate", result.stdout)
        self.assertIn("Degree: 2", result.stdout)
        self.assertIn("Result: not solved", result.stdout)
        self.assertIn("Discriminant preview: 1 (positive)", result.stdout)
        self.assertIn("Solver contract: inactive_preview_only", result.stdout)
        self.assertIn("Verification: preview_not_solved", result.stdout)
        self.assertIn("Claim scope: quadratic_equation_preview_no_solution_claim", result.stdout)
        self.assertNotIn("Result: x =", result.stdout)

    def test_cli_quadratic_preview_json_output(self) -> None:
        result = _run_cli(["2x^2 + 3x + 1 = 0", "--quadratic-preview", "--output-format", "json"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["status"], "recognized")
        self.assertEqual(data["classification"], "quadratic_candidate")
        self.assertEqual(data["degree"], 2)
        self.assertIsNone(data["result"])
        self.assertEqual(data["verification"]["status"], "preview_not_solved")
        self.assertEqual(data["standard_form"]["text"], "2*x^2 + 3*x + 1 = 0")
        self.assertEqual(data["discriminant_preview"]["value"]["text"], "1")
        self.assertEqual(data["discriminant_preview"]["classification"], "positive")
        self.assertEqual(data["solver_contract"]["status"], "inactive_preview_only")
        self.assertFalse(data["solver_contract"]["solution_claims_allowed"])
        self.assertEqual(data["trace_meta"]["mode"], "quadratic_equation_preview_mvp")

    def test_cli_quadratic_preview_unsupported_text_output(self) -> None:
        result = _run_cli(["(x + 1)(x - 1) = 0", "--quadratic-preview"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("Status: unsupported_expression", result.stdout)
        self.assertIn("Error: QUADRATIC_EQUATION_UNSUPPORTED_DEGREE", result.stdout)
        self.assertIn("Claim scope: no_claim_safe_shutdown", result.stdout)

    def test_cli_quadratic_preview_conflicts_with_linear_solve(self) -> None:
        result = _run_cli(["x^2 = 4", "--quadratic-preview", "--linear-solve"])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Nutze --linear-solve nicht zusammen", result.stderr)

    def test_cli_quadratic_solve_text_output(self) -> None:
        result = _run_cli(["x^2 - 4 = 0", "--quadratic-solve"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("BRUCE Quadratic Equation Solver", result.stdout)
        self.assertIn("Status: solved", result.stdout)
        self.assertIn("Result: x = -2, x = 2", result.stdout)
        self.assertIn("Solution set: two_real_roots", result.stdout)
        self.assertIn("Verification: verified_by_substitution", result.stdout)
        self.assertIn("Claim scope: quadratic_equation_solver_mvp", result.stdout)
        self.assertIn("Solver contract: active_rational_roots_only", result.stdout)

    def test_cli_quadratic_solve_json_output(self) -> None:
        result = _run_cli(["x^2 + 2*x + 1 = 0", "--quadratic-solve", "--output-format", "json"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["status"], "solved")
        self.assertEqual(data["mode"], "quadratic_equation_solver_mvp")
        self.assertEqual(data["result"]["solution_set"], "one_repeated_real_root")
        self.assertEqual([value["text"] for value in data["result"]["values"]], ["-1"])
        self.assertEqual(data["verification"]["status"], "verified_by_substitution")
        self.assertEqual(data["claim_scope"], "quadratic_equation_solver_mvp")
        self.assertIn("proof_steps", data)
        self.assertEqual(data["proof_steps"][-1]["step"], "emit_solution_claim")

    def test_cli_quadratic_solve_irrational_not_solved(self) -> None:
        result = _run_cli(["x^2 - 2 = 0", "--quadratic-solve"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("Status: unsupported_solution_type", result.stdout)
        self.assertIn("Result: not solved", result.stdout)
        self.assertIn("Claim scope: no_claim_safe_shutdown", result.stdout)
        self.assertIn("irrational roots are outside", result.stdout)

    def test_cli_quadratic_solve_conflicts_with_preview(self) -> None:
        result = _run_cli(["x^2 = 4", "--quadratic-solve", "--quadratic-preview"])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Nutze --quadratic-preview nicht zusammen", result.stderr)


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
