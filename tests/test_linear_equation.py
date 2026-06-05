import unittest

from bruce.linear_equation import (
    detect_linear_equation,
    maybe_extract_linear_terms,
    solve_linear_equation,
    split_equation,
)


class TestLinearEquationPreview(unittest.TestCase):
    def test_recognizes_x_plus_constant(self) -> None:
        self.assertRecognized("x + 3 = 7", lhs="x + 3", rhs="7")

    def test_recognizes_coefficient_times_x(self) -> None:
        self.assertRecognized("2*x = 10", lhs="2*x", rhs="10")

    def test_recognizes_linear_left_side(self) -> None:
        self.assertRecognized("2*x + 3 = 7", lhs="2*x + 3", rhs="7")

    def test_recognizes_variable_on_both_sides(self) -> None:
        self.assertRecognized("3*x - 5 = x + 7", lhs="3*x - 5", rhs="x + 7")

    def test_recognizes_rational_coefficients(self) -> None:
        self.assertRecognized("1/2*x + 1/3 = 5/6", lhs="1/2*x + 1/3", rhs="5/6")

    def test_empty_input_invalid(self) -> None:
        self.assertError("", "invalid_input", "LINEAR_EQUATION_EMPTY_INPUT")

    def test_missing_equals_invalid(self) -> None:
        self.assertError("x + 3", "invalid_input", "LINEAR_EQUATION_MISSING_EQUALS")

    def test_empty_rhs_invalid(self) -> None:
        self.assertError("x + 3 = ", "invalid_input", "LINEAR_EQUATION_EMPTY_SIDE")

    def test_empty_lhs_invalid(self) -> None:
        self.assertError("= 7", "invalid_input", "LINEAR_EQUATION_EMPTY_SIDE")

    def test_multiple_equals_invalid(self) -> None:
        self.assertError("x + 3 = 7 = 9", "invalid_input", "LINEAR_EQUATION_MULTIPLE_EQUALS")

    def test_power_is_unsupported(self) -> None:
        result = self.assertError("x^2 + 3 = 7", "unsupported_expression", "LINEAR_EQUATION_UNSUPPORTED_POWER")
        self.assertEqual(result["trace_meta"]["status"], "safe_shutdown")

    def test_x_times_x_is_unsupported(self) -> None:
        self.assertError("x*x = 4", "unsupported_expression", "LINEAR_EQUATION_UNSUPPORTED_NONLINEAR_TERM")

    def test_other_variable_is_unsupported(self) -> None:
        self.assertError("y + 3 = 7", "unsupported_expression", "LINEAR_EQUATION_UNSUPPORTED_VARIABLE")

    def test_sin_function_is_unsupported(self) -> None:
        self.assertError("sin(x) = 0", "unsupported_expression", "LINEAR_EQUATION_UNSUPPORTED_FUNCTION")

    def test_sqrt_function_is_unsupported(self) -> None:
        self.assertError("sqrt(x) = 2", "unsupported_expression", "LINEAR_EQUATION_UNSUPPORTED_FUNCTION")

    def test_split_equation_returns_sides(self) -> None:
        result = split_equation("  x + 3   =   7 ")
        self.assertEqual(result["status"], "recognized")
        self.assertEqual(result["lhs"], "x + 3")
        self.assertEqual(result["rhs"], "7")
        self.assertEqual(result["claim_scope"], "linear_equation_split_mvp")
        self.assertTrue(result["trace"])
        self.assertIn("trace_meta", result)
        self.assertIn("canonical_trace", result)
        self.assertIs(result["trace_meta"], result["canonical_trace"])

    def test_maybe_extract_linear_terms_extracts_linear_form(self) -> None:
        result = maybe_extract_linear_terms("2*x + 3")
        self.assertEqual(result["status"], "extracted")
        self.assertEqual(result["coefficient"]["text"], "2")
        self.assertEqual(result["constant"]["text"], "3")
        self.assertEqual(result["verification"]["status"], "linear_form_extracted")
        self.assertEqual(result["claim_scope"], "linear_form_extraction_mvp")
        self.assertTrue(result["trace"])
        self.assertIn("trace_meta", result)
        self.assertIn("canonical_trace", result)
        self.assertIs(result["trace_meta"], result["canonical_trace"])

    def test_maybe_extract_linear_terms_normalizes_implicit_coefficient(self) -> None:
        result = maybe_extract_linear_terms("2x + 3")
        self.assertEqual(result["status"], "extracted")
        self.assertEqual(result["prepared_input"], "2*x+3")
        self.assertEqual(result["simplified_input"], "2 * x + 3")
        self.assertEqual(result["canonical_form"], "2*x + 3")
        self.assertEqual(result["coefficient"]["text"], "2")
        self.assertEqual(result["constant"]["text"], "3")

    def test_maybe_extract_linear_terms_runs_simplifier_prepass(self) -> None:
        result = maybe_extract_linear_terms("2*x + 0")
        self.assertEqual(result["status"], "extracted")
        self.assertEqual(result["simplified_input"], "2 * x")
        self.assertEqual(result["canonical_form"], "2*x")
        prepass_steps = [step for step in result["trace"] if step.get("step") == "algebra_simplifier_prepass"]
        self.assertTrue(prepass_steps)
        self.assertEqual(prepass_steps[-1]["simplifier_status"], "simplified")

    def test_solve_x_plus_constant(self) -> None:
        self.assertSolved("x + 3 = 7", "4")

    def test_solve_coefficient_times_x(self) -> None:
        self.assertSolved("2*x = 10", "5")

    def test_solve_linear_left_side(self) -> None:
        self.assertSolved("2*x + 3 = 7", "2")

    def test_solve_implicit_coefficient(self) -> None:
        result = solve_linear_equation("2x + 3 = 7")
        self.assertEqual(result["status"], "solved")
        self.assertEqual(result["result"]["value"]["text"], "2")
        self.assertEqual(result["lhs"]["prepared_text"], "2*x+3")
        self.assertEqual(result["lhs"]["canonical_text"], "2*x + 3")
        self.assertTrue(any(step.get("step") == "normalize_equation_sides" for step in result["trace"]))

    def test_solve_implicit_parenthesized_coefficient(self) -> None:
        result = solve_linear_equation("2(x + 3) = 10")
        self.assertEqual(result["status"], "solved")
        self.assertEqual(result["result"]["value"]["text"], "2")
        self.assertEqual(result["lhs"]["prepared_text"], "2*(x+3)")
        self.assertEqual(result["lhs"]["canonical_text"], "2*x + 6")

    def test_solve_result_structure_has_normalized_fields_and_proof_steps(self) -> None:
        result = solve_linear_equation("2x + 3 = 7")
        self.assertEqual(result["status"], "solved")
        for field in [
            "status",
            "mode",
            "input",
            "normalized_input",
            "prepared_text",
            "simplified_text",
            "canonical_text",
            "variable",
            "lhs",
            "rhs",
            "normal_form",
            "result",
            "verification",
            "claim_scope",
            "trace",
            "trace_meta",
            "proof_steps",
        ]:
            self.assertIn(field, result)
        self.assertEqual(result["prepared_text"], "2*x+3 = 7")
        self.assertEqual(result["canonical_text"], "2*x + 3 = 7")
        self.assertTrue(any(step.get("step") == "divide_by_coefficient" for step in result["proof_steps"]))
        self.assertEqual(result["proof_steps"][-1]["step"], "verify_by_substitution")

    def test_solve_more_linear_edge_cases(self) -> None:
        cases = [
            ("2(x + 3) = 10", "2"),
            ("3(x - 2) = 6", "4"),
            ("-2x + 4 = 0", "2"),
            ("2x - x = 5", "5"),
            ("x/2 + 1 = 3", "4"),
            ("(x + 2)/2 = 3", "4"),
        ]
        for expression, expected in cases:
            with self.subTest(expression=expression):
                self.assertSolved(expression, expected)

    def test_solve_variable_on_both_sides(self) -> None:
        self.assertSolved("3*x - 5 = x + 7", "6")

    def test_solve_rational_coefficients(self) -> None:
        self.assertSolved("1/2*x + 1/3 = 5/6", "1")

    def test_solve_negative_x(self) -> None:
        self.assertSolved("-x + 3 = 1", "2")

    def test_solve_x_minus_fraction(self) -> None:
        self.assertSolved("x - 1/2 = 3/2", "2")

    def test_solve_decimal_coefficient(self) -> None:
        self.assertSolved("0.5*x + 1 = 2", "2")

    def test_solve_x_plus_x(self) -> None:
        self.assertSolved("x + x = 4", "2")

    def test_solve_two_x_plus_x(self) -> None:
        self.assertSolved("2*x + x = 9", "3")

    def test_solve_x_divided_by_two(self) -> None:
        self.assertSolved("x/2 + 1 = 3", "4")

    def test_no_solution(self) -> None:
        result = solve_linear_equation("x + 1 = x + 2")
        self.assertEqual(result["status"], "no_solution")
        self.assertEqual(result["result"]["kind"], "no_solution")
        self.assertEqual(result["verification"]["status"], "contradiction_verified")
        self.assertEqual(result["claim_scope"], "linear_equation_solver_mvp")
        self.assertNotIn("value", result["result"])
        self.assertIn("normal_form", result)
        self.assertIn("proof_steps", result)
        self.assertNotIn("x =", result["result"]["text"])

    def test_infinite_solutions(self) -> None:
        result = solve_linear_equation("x + 1 = x + 1")
        self.assertEqual(result["status"], "infinite_solutions")
        self.assertEqual(result["result"]["kind"], "infinite_solutions")
        self.assertEqual(result["verification"]["status"], "identity_verified")
        self.assertEqual(result["claim_scope"], "linear_equation_solver_mvp")
        self.assertNotIn("value", result["result"])
        self.assertIn("normal_form", result)
        self.assertIn("proof_steps", result)
        self.assertNotIn("x =", result["result"]["text"])

    def test_solution_set_edge_cases(self) -> None:
        cases = [
            ("0*x + 1 = 1", "infinite_solutions", "identity_verified"),
            ("0*x + 1 = 2", "no_solution", "contradiction_verified"),
            ("2(x + 1) = 2x + 2", "infinite_solutions", "identity_verified"),
            ("2(x + 1) = 2x + 3", "no_solution", "contradiction_verified"),
        ]
        for expression, status, verification_status in cases:
            with self.subTest(expression=expression):
                result = solve_linear_equation(expression)
                self.assertEqual(result["status"], status)
                self.assertEqual(result["verification"]["status"], verification_status)
                self.assertEqual(result["claim_scope"], "linear_equation_solver_mvp")
                self.assertNotIn("value", result["result"])
                self.assertNotIn("x =", result["result"]["text"])
                self.assertIn("normal_form", result)
                self.assertIn("proof_steps", result)

    def test_solve_rejects_power(self) -> None:
        self.assertSolveError("x^2 + 3 = 7", "unsupported_expression", "LINEAR_EQUATION_UNSUPPORTED_POWER")

    def test_solve_rejects_x_times_x(self) -> None:
        self.assertSolveError("x*x = 4", "unsupported_expression", "LINEAR_EQUATION_UNSUPPORTED_NONLINEAR_TERM")

    def test_solve_rejects_implicit_nonlinear_multiplication(self) -> None:
        self.assertSolveError(
            "x(x + 1) = 2",
            "unsupported_expression",
            "LINEAR_EQUATION_UNSUPPORTED_NONLINEAR_MULTIPLICATION",
        )

    def test_solve_rejects_function(self) -> None:
        self.assertSolveError("sin(x) = 0", "unsupported_expression", "LINEAR_EQUATION_UNSUPPORTED_FUNCTION")

    def test_solve_rejects_sqrt_function(self) -> None:
        self.assertSolveError("sqrt(x) = 2", "unsupported_expression", "LINEAR_EQUATION_UNSUPPORTED_FUNCTION")

    def test_solve_rejects_exponential_variable(self) -> None:
        self.assertSolveError("2^x = 8", "unsupported_expression", "LINEAR_EQUATION_UNSUPPORTED_POWER")

    def test_solve_rejects_other_variable_example(self) -> None:
        self.assertSolveError("y + 1 = 2", "unsupported_expression", "LINEAR_EQUATION_UNSUPPORTED_VARIABLE")

    def test_solve_rejects_fraction_with_variable_denominator(self) -> None:
        self.assertSolveError("1/(x + 1) = 2", "unsupported_expression", "LINEAR_EQUATION_UNSUPPORTED_DIVISION_BY_VARIABLE")

    def test_solve_rejects_division_by_variable(self) -> None:
        self.assertSolveError("1/x = 2", "unsupported_expression", "LINEAR_EQUATION_UNSUPPORTED_DIVISION_BY_VARIABLE")

    def test_solve_rejects_division_by_zero(self) -> None:
        self.assertSolveError("x/0 = 1", "invalid_input", "LINEAR_EQUATION_DIVISION_BY_ZERO")

    def test_solve_rejects_other_variable(self) -> None:
        self.assertSolveError("y + 3 = 7", "unsupported_expression", "LINEAR_EQUATION_UNSUPPORTED_VARIABLE")

    def test_solve_empty_input_invalid(self) -> None:
        self.assertSolveError("", "invalid_input", "LINEAR_EQUATION_EMPTY_INPUT")

    def test_solve_missing_equals_invalid(self) -> None:
        self.assertSolveError("x + 3", "invalid_input", "LINEAR_EQUATION_MISSING_EQUALS")

    def test_nonlinear_inputs_never_produce_solution_claims(self) -> None:
        cases = [
            "x(x + 1) = 2",
            "(x + 1)(x - 1) = 0",
            "2x(x + 1) = 0",
            "x^2 = 4",
            "x**2 = 4",
            "2^x = 8",
            "1/(x + 1) = 2",
            "x/(x + 1) = 2",
            "sqrt(x) = 2",
            "sin(x) = 0",
        ]
        for expression in cases:
            with self.subTest(expression=expression):
                result = solve_linear_equation(expression)
                self.assertIn(result["status"], {"unsupported_expression", "invalid_input"})
                self.assertIsNone(result["result"])
                self.assertEqual(result["claim_scope"], "no_claim_safe_shutdown")
                self.assertEqual(result["verification"]["status"], "not_reached")
                self.assertIn("error", result)
                self.assertIn("trace", result)
                self.assertIn("trace_meta", result)

    def assertRecognized(self, expression: str, *, lhs: str, rhs: str) -> None:
        result = detect_linear_equation(expression)
        self.assertEqual(result["status"], "recognized")
        self.assertEqual(result["mode"], "linear_equation_mvp")
        self.assertEqual(result["lhs"], lhs)
        self.assertEqual(result["rhs"], rhs)
        self.assertEqual(result["variable"], "x")
        self.assertIsNone(result["result"])
        self.assertEqual(result["verification"]["status"], "recognized_not_solved")
        self.assertEqual(result["claim_scope"], "linear_equation_recognition_mvp")
        self.assertTrue(result["trace"])
        self.assertIn("trace_meta", result)
        self.assertIn("canonical_trace", result)
        self.assertIn("not implemented", result["note"])

    def assertError(self, expression: str, status: str, code: str) -> dict:
        result = detect_linear_equation(expression)
        self.assertEqual(result["status"], status)
        self.assertIsNone(result["result"])
        self.assertEqual(result["error"]["code"], code)
        self.assertEqual(result["verification"]["status"], "not_reached")
        self.assertEqual(result["claim_scope"], "no_claim_safe_shutdown")
        self.assertTrue(result["trace"])
        self.assertIn("trace_meta", result)
        self.assertIn("canonical_trace", result)
        return result

    def assertSolved(self, expression: str, expected_text: str) -> None:
        result = solve_linear_equation(expression)
        self.assertEqual(result["status"], "solved")
        self.assertEqual(result["mode"], "linear_equation_solver_mvp")
        self.assertEqual(result["result"]["value"]["text"], expected_text)
        self.assertEqual(result["result"]["text"], f"x = {expected_text}")
        self.assertEqual(result["verification"]["status"], "verified_by_substitution")
        self.assertEqual(result["claim_scope"], "linear_equation_solver_mvp")
        self.assertTrue(result["trace"])
        self.assertIn("trace_meta", result)
        self.assertIn("canonical_trace", result)
        self.assertIn("prepared_text", result)
        self.assertIn("canonical_text", result)
        self.assertIn("proof_steps", result)
        self.assertTrue(any(step.get("step") == "verify_by_substitution" for step in result["proof_steps"]))

    def assertSolveError(self, expression: str, status: str, code: str) -> None:
        result = solve_linear_equation(expression)
        self.assertEqual(result["status"], status)
        self.assertIsNone(result["result"])
        self.assertEqual(result["error"]["code"], code)
        self.assertEqual(result["verification"]["status"], "not_reached")
        self.assertEqual(result["claim_scope"], "no_claim_safe_shutdown")
        self.assertTrue(result["trace"])
        self.assertIn("trace_meta", result)
        self.assertIn("canonical_trace", result)


if __name__ == "__main__":
    unittest.main()
