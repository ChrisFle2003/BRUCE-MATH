import unittest

from bruce.algebra_simplifier import simplify_expression
from bruce.rewrite_rules import analyze_rewrite_n_passes


class TestAlgebraSimplifier(unittest.TestCase):
    def test_simplify_additive_identity_right(self) -> None:
        result = simplify_expression("x + 0")
        self.assertEqual(result["status"], "simplified")
        self.assertEqual(result["after"], "x")
        self.assertIn({"pass_index": 1, "rule_id": "additive_identity_right", "version": "v1"}, result["applied_rules"])

    def test_simplify_additive_identity_left(self) -> None:
        result = simplify_expression("0 + x")
        self.assertEqual(result["status"], "simplified")
        self.assertEqual(result["after"], "x")
        self.assertIn({"pass_index": 1, "rule_id": "additive_identity_left", "version": "v1"}, result["applied_rules"])

    def test_simplify_multiplicative_identity_right(self) -> None:
        result = simplify_expression("x * 1")
        self.assertEqual(result["status"], "simplified")
        self.assertEqual(result["after"], "x")
        self.assertIn({"pass_index": 1, "rule_id": "multiplicative_identity_right", "version": "v1"}, result["applied_rules"])

    def test_simplify_multiplicative_identity_left(self) -> None:
        result = simplify_expression("1 * x")
        self.assertEqual(result["status"], "simplified")
        self.assertEqual(result["after"], "x")
        self.assertIn({"pass_index": 1, "rule_id": "multiplicative_identity_left", "version": "v1"}, result["applied_rules"])

    def test_simplify_multiplicative_zero_right(self) -> None:
        result = simplify_expression("x * 0")
        self.assertEqual(result["status"], "simplified")
        self.assertEqual(result["after"], "0")
        self.assertIn({"pass_index": 1, "rule_id": "multiplicative_zero_right", "version": "v1"}, result["applied_rules"])

    def test_simplify_multiplicative_zero_left(self) -> None:
        result = simplify_expression("0 * x")
        self.assertEqual(result["status"], "simplified")
        self.assertEqual(result["after"], "0")
        self.assertIn({"pass_index": 1, "rule_id": "multiplicative_zero_left", "version": "v1"}, result["applied_rules"])

    def test_simplify_nested_expression(self) -> None:
        result = simplify_expression("((x + 0) * 1) + 0")
        self.assertEqual(result["status"], "simplified")
        self.assertEqual(result["after"], "x")

    def test_simplify_unchanged_expression(self) -> None:
        result = simplify_expression("x + 1")
        self.assertEqual(result["status"], "unchanged")
        self.assertEqual(result["after"], "x + 1")
        self.assertEqual(result["applied_rules"], [])

    def test_simplify_invalid_input(self) -> None:
        result = simplify_expression("sin(x)")
        self.assertEqual(result["status"], "invalid_input")
        self.assertFalse(result["changed"])

    def test_simplify_invalid_limit(self) -> None:
        result = simplify_expression("x + 0", max_passes=999)
        self.assertEqual(result["status"], "invalid_limit")
        self.assertFalse(result["changed"])
        self.assertEqual(result["applied_rules"], [])

    def test_simplify_component_versions_contains_simplifier(self) -> None:
        result = simplify_expression("x + 0")
        self.assertTrue(
            any(
                item.get("component_id") == "algebra_simplifier_mvp" and item.get("version") == "v1"
                for item in result.get("component_versions", [])
                if isinstance(item, dict)
            )
        )

    def test_simplify_trace_contains_simplifier_profile(self) -> None:
        result = simplify_expression("x + 0")
        self.assertTrue(
            any(
                step.get("step") == "algebra_simplifier"
                and step.get("component_id") == "algebra_simplifier_mvp"
                and step.get("version") == "v1"
                for step in result.get("trace", [])
                if isinstance(step, dict)
            )
        )

    def test_simplify_trace_contains_rule_versions(self) -> None:
        result = simplify_expression("(x + 0) * 1")
        matched = [
            step
            for step in result.get("trace", [])
            if isinstance(step, dict) and step.get("step") == "apply_rewrite_rule_once" and step.get("status") == "matched"
        ]
        self.assertTrue(matched)
        self.assertTrue(all(step.get("rule_id") and step.get("version") for step in matched))

    def test_simplify_applied_rules_have_pass_index(self) -> None:
        result = simplify_expression("(x + 0) * 1")
        self.assertTrue(result["applied_rules"])
        self.assertTrue(all(isinstance(item.get("pass_index"), int) for item in result["applied_rules"]))

    def test_simplify_does_not_add_new_rules(self) -> None:
        result = simplify_expression("x - 0")
        self.assertEqual(result["status"], "unchanged")
        self.assertEqual(result["after"], "x - 0")
        self.assertEqual(result["applied_rules"], [])

    def test_simplify_bool_limit_rejected(self) -> None:
        result = simplify_expression("x + 0", max_passes=True)
        self.assertEqual(result["status"], "invalid_limit")
        self.assertFalse(result["changed"])

    def test_existing_rewrite_n_passes_still_works(self) -> None:
        result = analyze_rewrite_n_passes("x + 0", max_passes=3)
        self.assertEqual(result["status"], "rewritten")
        self.assertEqual(result["after"], "x")


if __name__ == "__main__":
    unittest.main()
