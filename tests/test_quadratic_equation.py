import unittest

from bruce.quadratic_equation import preview_quadratic_equation, solve_quadratic_equation


class TestQuadraticEquationPreview(unittest.TestCase):
    def test_recognizes_simple_x_squared(self) -> None:
        result = preview_quadratic_equation("x^2 = 4")
        self.assertQuadraticPreview(result)
        self.assertEqual(result["standard_form"]["a"]["text"], "1")
        self.assertEqual(result["standard_form"]["b"]["text"], "0")
        self.assertEqual(result["standard_form"]["c"]["text"], "-4")
        self.assertEqual(result["standard_form"]["text"], "x^2 - 4 = 0")

    def test_recognizes_star_star_x_squared(self) -> None:
        result = preview_quadratic_equation("x**2 + 3*x + 2 = 0")
        self.assertQuadraticPreview(result)
        self.assertEqual(result["standard_form"]["text"], "x^2 + 3*x + 2 = 0")
        self.assertEqual(result["discriminant_preview"]["classification"], "positive")

    def test_recognizes_ax2_bx_c(self) -> None:
        result = preview_quadratic_equation("2*x^2 + 3*x + 1 = 0")
        self.assertQuadraticPreview(result)
        self.assertEqual(result["standard_form"]["a"]["text"], "2")
        self.assertEqual(result["standard_form"]["b"]["text"], "3")
        self.assertEqual(result["standard_form"]["c"]["text"], "1")
        self.assertEqual(result["discriminant_preview"]["value"]["text"], "1")

    def test_solver_contract_is_preview_only(self) -> None:
        result = preview_quadratic_equation("x^2 + 3*x + 2 = 0")
        self.assertQuadraticPreview(result)
        contract = result["solver_contract"]
        self.assertEqual(contract["status"], "inactive_preview_only")
        self.assertFalse(contract["solution_claims_allowed"])
        self.assertEqual(contract["verification_required"], "verified_by_substitution")
        self.assertEqual(contract["document"], "docs/QUADRATIC_SOLVER_CONTRACT.md")
        self.assertIn("substitution_verification", contract["required_before_activation"])
        self.assertIn("preview output must not contain roots", contract["note"])

    def test_discriminant_preview_zero(self) -> None:
        result = preview_quadratic_equation("x^2 + 2*x + 1 = 0")
        self.assertQuadraticPreview(result)
        self.assertEqual(result["discriminant_preview"]["value"]["text"], "0")
        self.assertEqual(result["discriminant_preview"]["classification"], "zero")
        self.assertIsNone(result["result"])

    def test_discriminant_preview_negative(self) -> None:
        result = preview_quadratic_equation("x^2 + 1 = 0")
        self.assertQuadraticPreview(result)
        self.assertEqual(result["discriminant_preview"]["value"]["text"], "-4")
        self.assertEqual(result["discriminant_preview"]["classification"], "negative")
        self.assertIsNone(result["result"])

    def test_recognizes_implicit_ax2_bx_c(self) -> None:
        result = preview_quadratic_equation("2x^2 + 3x + 1 = 0")
        self.assertQuadraticPreview(result)
        self.assertEqual(result["prepared_text"], "2*x^2+3*x+1 = 0")
        self.assertEqual(result["standard_form"]["text"], "2*x^2 + 3*x + 1 = 0")

    def test_classifies_linear_input_as_not_quadratic_without_solving(self) -> None:
        result = preview_quadratic_equation("x + 1 = 2")
        self.assertEqual(result["status"], "not_quadratic")
        self.assertEqual(result["classification"], "not_quadratic")
        self.assertEqual(result["degree"], 1)
        self.assertIsNone(result["result"])
        self.assertEqual(result["verification"]["status"], "preview_not_solved")
        self.assertEqual(result["claim_scope"], "quadratic_equation_preview_no_solution_claim")
        self.assertIsNone(result["discriminant_preview"])

    def test_rejects_factored_quadratic_to_avoid_cas_expansion(self) -> None:
        self.assertPreviewError("(x + 1)(x - 1) = 0", "unsupported_expression", "QUADRATIC_EQUATION_UNSUPPORTED_DEGREE")

    def test_rejects_x_times_x_to_keep_preview_scope_explicit(self) -> None:
        self.assertPreviewError("x*x = 4", "unsupported_expression", "QUADRATIC_EQUATION_UNSUPPORTED_DEGREE")

    def test_rejects_degree_above_two(self) -> None:
        self.assertPreviewError("x^3 = 1", "unsupported_expression", "QUADRATIC_EQUATION_UNSUPPORTED_POWER")

    def test_rejects_power_of_expression(self) -> None:
        self.assertPreviewError("(x + 1)^2 = 0", "unsupported_expression", "QUADRATIC_EQUATION_UNSUPPORTED_POWER")

    def test_rejects_division_by_variable(self) -> None:
        self.assertPreviewError("1/x = 2", "unsupported_expression", "QUADRATIC_EQUATION_UNSUPPORTED_DIVISION_BY_VARIABLE")

    def test_rejects_function(self) -> None:
        self.assertPreviewError("sqrt(x) = 2", "unsupported_expression", "QUADRATIC_EQUATION_UNSUPPORTED_FUNCTION")

    def test_rejects_other_variable(self) -> None:
        self.assertPreviewError("x^2 + y = 0", "unsupported_expression", "QUADRATIC_EQUATION_UNSUPPORTED_VARIABLE")

    def test_missing_equals_invalid(self) -> None:
        self.assertPreviewError("x^2 + 1", "invalid_input", "QUADRATIC_EQUATION_MISSING_EQUALS")

    def assertQuadraticPreview(self, result: dict) -> None:
        self.assertEqual(result["status"], "recognized")
        self.assertEqual(result["mode"], "quadratic_equation_preview_mvp")
        self.assertEqual(result["classification"], "quadratic_candidate")
        self.assertEqual(result["degree"], 2)
        self.assertIsNone(result["result"])
        self.assertEqual(result["verification"]["status"], "preview_not_solved")
        self.assertEqual(result["claim_scope"], "quadratic_equation_preview_no_solution_claim")
        self.assertIn("trace", result)
        self.assertIn("trace_meta", result)
        self.assertIn("canonical_trace", result)
        self.assertIn("solving is not implemented", result["note"])
        self.assertIn("discriminant_preview", result)
        self.assertIn("solver_contract", result)
        self.assertFalse(result["solver_contract"]["solution_claims_allowed"])
        self.assertIsNone(result["result"])

    def assertPreviewError(self, expression: str, status: str, code: str) -> None:
        result = preview_quadratic_equation(expression)
        self.assertEqual(result["status"], status)
        self.assertIsNone(result["result"])
        self.assertEqual(result["error"]["code"], code)
        self.assertEqual(result["verification"]["status"], "not_reached")
        self.assertEqual(result["claim_scope"], "no_claim_safe_shutdown")
        self.assertIn("solver_contract", result)
        self.assertFalse(result["solver_contract"]["solution_claims_allowed"])
        self.assertIn("trace", result)
        self.assertIn("trace_meta", result)
        self.assertIn("canonical_trace", result)


class TestQuadraticEquationSolver(unittest.TestCase):
    SOLVED_BENCHMARK_CASES = [
        ("x^2 - 4 = 0", "two_real_roots", ["-2", "2"]),
        ("x^2 + 2*x + 1 = 0", "one_repeated_real_root", ["-1"]),
        ("2*x^2 + 3*x + 1 = 0", "two_real_roots", ["-1", "-1/2"]),
        ("3*x^2 - 6*x + 3 = 0", "one_repeated_real_root", ["1"]),
        ("2x^2 = 8", "two_real_roots", ["-2", "2"]),
        ("1/2*x^2 + x + 1/2 = 0", "one_repeated_real_root", ["-1"]),
    ]

    UNSUPPORTED_SOLUTION_BENCHMARK_CASES = [
        ("x^2 - 2 = 0", "irrational roots"),
        ("2*x^2 - 3 = 0", "irrational roots"),
        ("x^2 + 1 = 0", "negative discriminant"),
        ("4*x^2 + 4*x + 4 = 0", "negative discriminant"),
    ]

    UNSUPPORTED_INPUT_BENCHMARK_CASES = [
        ("x + 1 = 2", "not_quadratic"),
        ("(x + 1)(x - 1) = 0", "unsupported_expression"),
        ("x*x = 4", "unsupported_expression"),
        ("sqrt(x) = 2", "unsupported_expression"),
    ]

    def test_solver_benchmark_solved_rational_cases(self) -> None:
        for expression, solution_set, expected_values in self.SOLVED_BENCHMARK_CASES:
            with self.subTest(expression=expression):
                result = solve_quadratic_equation(expression)
                self.assertEqual(result["status"], "solved")
                self.assertEqual(result["result"]["solution_set"], solution_set)
                self.assertEqual([value["text"] for value in result["result"]["values"]], expected_values)
                self.assertEqual(result["verification"]["status"], "verified_by_substitution")
                self.assertEqual(result["claim_scope"], "quadratic_equation_solver_mvp")
                self.assertIn("proof_steps", result)
                self.assertEqual(result["proof_steps"][-1]["step"], "emit_solution_claim")
                self.assertTrue(any(step.get("step") == "derive_candidate_roots" for step in result["proof_steps"]))
                self.assertTrue(all(check["status"] == "ok" for check in result["verification"]["checks"]))

    def test_solver_benchmark_unsupported_solution_types(self) -> None:
        for expression, note_fragment in self.UNSUPPORTED_SOLUTION_BENCHMARK_CASES:
            with self.subTest(expression=expression):
                result = solve_quadratic_equation(expression)
                self.assertEqual(result["status"], "unsupported_solution_type")
                self.assertIsNone(result["result"])
                self.assertEqual(result["verification"]["status"], "not_reached")
                self.assertEqual(result["claim_scope"], "no_claim_safe_shutdown")
                self.assertIn(note_fragment, result["note"])
                self.assertIn("proof_steps", result)
                self.assertTrue(any(step.get("step") == "derive_candidate_roots" for step in result["proof_steps"]))

    def test_solver_benchmark_unsupported_inputs_do_not_claim_roots(self) -> None:
        for expression, expected_status in self.UNSUPPORTED_INPUT_BENCHMARK_CASES:
            with self.subTest(expression=expression):
                result = solve_quadratic_equation(expression)
                self.assertEqual(result["status"], expected_status)
                self.assertIsNone(result["result"])
                self.assertEqual(result["verification"]["status"], "not_reached")
                self.assertEqual(result["claim_scope"], "no_claim_safe_shutdown")
                self.assertIn("proof_steps", result)

    def test_solves_two_rational_roots(self) -> None:
        result = solve_quadratic_equation("x^2 - 4 = 0")
        self.assertEqual(result["status"], "solved")
        self.assertEqual(result["mode"], "quadratic_equation_solver_mvp")
        self.assertEqual(result["result"]["solution_set"], "two_real_roots")
        self.assertEqual([value["text"] for value in result["result"]["values"]], ["-2", "2"])
        self.assertEqual(result["result"]["text"], "x = -2, x = 2")
        self.assertEqual(result["verification"]["status"], "verified_by_substitution")
        self.assertEqual(result["claim_scope"], "quadratic_equation_solver_mvp")
        self.assertEqual(result["solver_contract"]["status"], "active_rational_roots_only")
        self.assertTrue(result["solver_contract"]["solution_claims_allowed"])
        self.assertIn("proof_steps", result)
        self.assertEqual(result["proof_steps"][0]["step"], "extract_quadratic_forms")
        self.assertTrue(any(step.get("step") == "verify_by_substitution" for step in result["proof_steps"]))
        self.assertTrue(all(check["status"] == "ok" for check in result["verification"]["checks"]))

    def test_solves_repeated_rational_root(self) -> None:
        result = solve_quadratic_equation("x^2 + 2*x + 1 = 0")
        self.assertEqual(result["status"], "solved")
        self.assertEqual(result["result"]["solution_set"], "one_repeated_real_root")
        self.assertEqual([value["text"] for value in result["result"]["values"]], ["-1"])
        self.assertEqual(result["verification"]["status"], "verified_by_substitution")

    def test_solves_fractional_rational_roots(self) -> None:
        result = solve_quadratic_equation("2*x^2 + 3*x + 1 = 0")
        self.assertEqual(result["status"], "solved")
        self.assertEqual([value["text"] for value in result["result"]["values"]], ["-1", "-1/2"])
        self.assertEqual(result["verification"]["status"], "verified_by_substitution")

    def test_irrational_roots_are_not_claimed(self) -> None:
        result = solve_quadratic_equation("x^2 - 2 = 0")
        self.assertEqual(result["status"], "unsupported_solution_type")
        self.assertIsNone(result["result"])
        self.assertEqual(result["verification"]["status"], "not_reached")
        self.assertEqual(result["claim_scope"], "no_claim_safe_shutdown")
        self.assertIn("irrational roots", result["note"])
        self.assertIn("proof_steps", result)
        self.assertEqual(result["proof_steps"][-1]["reason"], "irrational_roots_outside_mvp")

    def test_negative_discriminant_is_not_solved_in_mvp(self) -> None:
        result = solve_quadratic_equation("x^2 + 1 = 0")
        self.assertEqual(result["status"], "unsupported_solution_type")
        self.assertIsNone(result["result"])
        self.assertEqual(result["verification"]["status"], "not_reached")
        self.assertEqual(result["claim_scope"], "no_claim_safe_shutdown")
        self.assertIn("negative discriminant", result["note"])
        self.assertIn("proof_steps", result)
        self.assertEqual(result["proof_steps"][-1]["reason"], "negative_discriminant_outside_rational_root_mvp")

    def test_non_quadratic_input_is_not_solved(self) -> None:
        result = solve_quadratic_equation("x + 1 = 2")
        self.assertEqual(result["status"], "not_quadratic")
        self.assertIsNone(result["result"])
        self.assertEqual(result["claim_scope"], "no_claim_safe_shutdown")
        self.assertIn("proof_steps", result)
        self.assertEqual(result["proof_steps"][0]["step"], "activate_quadratic_solver")


if __name__ == "__main__":
    unittest.main()
