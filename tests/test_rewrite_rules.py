import unittest

from bruce.expression import expression_to_dict, expression_to_string, parse_expression
from bruce.rewrite_rules import (
    analyze_rewrite_n_passes,
    analyze_rewrite_one_pass,
    analyze_rewrite_once,
    apply_first_matching_rule_once,
    apply_rewrite_rule_once,
    rewrite_n_passes,
)


class TestRewriteRules(unittest.TestCase):
    def test_additive_identity_right(self) -> None:
        node = parse_expression("x + 0")
        result = apply_rewrite_rule_once(node, "additive_identity_right")
        self.assertTrue(result["changed"])
        self.assertEqual(result["rule_version"], "v1")
        self.assertEqual(expression_to_string(result["result_node"]), "x")

    def test_additive_identity_left(self) -> None:
        node = parse_expression("0 + x")
        result = apply_rewrite_rule_once(node, "additive_identity_left")
        self.assertTrue(result["changed"])
        self.assertEqual(result["rule_version"], "v1")
        self.assertEqual(expression_to_string(result["result_node"]), "x")

    def test_multiplicative_identity_right(self) -> None:
        node = parse_expression("x * 1")
        result = apply_rewrite_rule_once(node, "multiplicative_identity_right")
        self.assertTrue(result["changed"])
        self.assertEqual(expression_to_string(result["result_node"]), "x")

    def test_multiplicative_identity_left(self) -> None:
        node = parse_expression("1 * x")
        result = apply_rewrite_rule_once(node, "multiplicative_identity_left")
        self.assertTrue(result["changed"])
        self.assertEqual(expression_to_string(result["result_node"]), "x")

    def test_multiplicative_zero_right(self) -> None:
        node = parse_expression("x * 0")
        result = apply_rewrite_rule_once(node, "multiplicative_zero_right")
        self.assertTrue(result["changed"])
        self.assertEqual(expression_to_string(result["result_node"]), "0")

    def test_multiplicative_zero_left(self) -> None:
        node = parse_expression("0 * x")
        result = apply_rewrite_rule_once(node, "multiplicative_zero_left")
        self.assertTrue(result["changed"])
        self.assertEqual(expression_to_string(result["result_node"]), "0")

    def test_no_rule_match_for_x_plus_1(self) -> None:
        node = parse_expression("x + 1")
        result = apply_first_matching_rule_once(node)
        self.assertFalse(result["changed"])
        self.assertIsNone(result["applied_rule"])
        self.assertEqual(expression_to_string(result["result_node"]), "x + 1")

    def test_unknown_rule_id_rejected(self) -> None:
        node = parse_expression("x + 0")
        with self.assertRaises(ValueError):
            apply_rewrite_rule_once(node, "unknown_rule")

    def test_apply_first_matching_rule_order_is_deterministic(self) -> None:
        node = parse_expression("0 * 1")
        result = apply_first_matching_rule_once(node)
        self.assertTrue(result["changed"])
        self.assertEqual(result["applied_rule"], "multiplicative_identity_right")
        self.assertEqual(expression_to_string(result["result_node"]), "0")

    def test_analyze_rewrite_once_success(self) -> None:
        result = analyze_rewrite_once("x + 0")
        self.assertEqual(result["status"], "rewritten")
        self.assertEqual(result["before"], "x + 0")
        self.assertEqual(result["after"], "x")
        self.assertEqual(result["applied_rule"], "additive_identity_right")
        self.assertEqual(result["rule_version"], "v1")

    def test_analyze_rewrite_once_unchanged(self) -> None:
        result = analyze_rewrite_once("x + 1")
        self.assertEqual(result["status"], "unchanged")
        self.assertEqual(result["before"], "x + 1")
        self.assertEqual(result["after"], "x + 1")
        self.assertIsNone(result["applied_rule"])

    def test_analyze_rewrite_once_invalid_input(self) -> None:
        result = analyze_rewrite_once("sin(x)")
        self.assertEqual(result["status"], "invalid_input")
        self.assertIsNone(result["before"])
        self.assertIsNone(result["after"])
        self.assertIsNone(result["applied_rule"])

    def test_rewrite_trace_contains_rule_version(self) -> None:
        result = analyze_rewrite_once("x + 0")
        self.assertTrue(
            any(
                step.get("step") == "apply_rewrite_rule_once"
                and step.get("rule_id") == "additive_identity_right"
                and step.get("version") == "v1"
                and step.get("rule_version") == "v1"
                for step in result.get("trace", [])
                if isinstance(step, dict)
            )
        )

    def test_rewrite_component_versions_contains_rewrite_rules_mvp(self) -> None:
        result = analyze_rewrite_once("x + 0")
        self.assertTrue(
            any(
                v.get("component_id") == "rewrite_rules_mvp" and v.get("version") == "v1"
                for v in result.get("component_versions", [])
                if isinstance(v, dict)
            )
        )

    def test_existing_expression_parser_version_still_present(self) -> None:
        parsed = analyze_rewrite_once("x + 0")
        self.assertTrue(
            any(
                v.get("component_id") == "expression_parser_parentheses" and v.get("version") == "v2"
                for v in parsed.get("component_versions", [])
                if isinstance(v, dict)
            )
        )

    def test_rewrite_one_pass_x_plus_zero(self) -> None:
        result = analyze_rewrite_one_pass("x + 0")
        self.assertEqual(result["status"], "rewritten")
        self.assertEqual(result["after"], "x")
        self.assertEqual(result["applied_rules"], [{"rule_id": "additive_identity_right", "version": "v1"}])

    def test_rewrite_one_pass_nested_left_then_root(self) -> None:
        result = analyze_rewrite_one_pass("(x + 0) * 1")
        self.assertEqual(result["status"], "rewritten")
        self.assertEqual(result["after"], "x")
        self.assertEqual(
            result["applied_rules"],
            [
                {"rule_id": "additive_identity_right", "version": "v1"},
                {"rule_id": "multiplicative_identity_right", "version": "v1"},
            ],
        )

    def test_rewrite_one_pass_nested_zero_multiplication(self) -> None:
        result = analyze_rewrite_one_pass("(x + 0) * 0")
        self.assertEqual(result["status"], "rewritten")
        self.assertEqual(result["after"], "0")
        self.assertEqual(
            result["applied_rules"],
            [
                {"rule_id": "additive_identity_right", "version": "v1"},
                {"rule_id": "multiplicative_zero_right", "version": "v1"},
            ],
        )

    def test_rewrite_one_pass_both_children(self) -> None:
        result = analyze_rewrite_one_pass("(x + 0) + (0 + y)")
        self.assertEqual(result["status"], "rewritten")
        self.assertEqual(result["after"], "x + y")
        self.assertEqual(
            result["applied_rules"],
            [
                {"rule_id": "additive_identity_right", "version": "v1"},
                {"rule_id": "additive_identity_left", "version": "v1"},
            ],
        )

    def test_rewrite_one_pass_unchanged(self) -> None:
        result = analyze_rewrite_one_pass("x + 1")
        self.assertEqual(result["status"], "unchanged")
        self.assertFalse(result["changed"])
        self.assertEqual(result["applied_rules"], [])

    def test_rewrite_one_pass_invalid_input(self) -> None:
        result = analyze_rewrite_one_pass("sin(x)")
        self.assertEqual(result["status"], "invalid_input")
        self.assertFalse(result["changed"])
        self.assertEqual(result["applied_rules"], [])

    def test_rewrite_one_pass_trace_contains_versions(self) -> None:
        result = analyze_rewrite_one_pass("(x + 0) * 1")
        matched_steps = [
            step
            for step in result.get("trace", [])
            if isinstance(step, dict) and step.get("step") == "apply_rewrite_rule_once" and step.get("status") == "matched"
        ]
        self.assertEqual(len(matched_steps), 2)
        self.assertTrue(all(step.get("rule_id") and step.get("version") for step in matched_steps))

    def test_rewrite_one_pass_component_versions_contains_profile(self) -> None:
        result = analyze_rewrite_one_pass("x + 0")
        self.assertTrue(
            any(
                v.get("component_id") == "rewrite_one_pass_mvp" and v.get("version") == "v1"
                for v in result.get("component_versions", [])
                if isinstance(v, dict)
            )
        )

    def test_rewrite_one_pass_is_not_fixpoint_loop(self) -> None:
        result = analyze_rewrite_one_pass("(x + 0) * 1")
        self.assertEqual(len(result["applied_rules"]), 2)
        self.assertEqual(
            [item["rule_id"] for item in result["applied_rules"]],
            ["additive_identity_right", "multiplicative_identity_right"],
        )

    def test_rewrite_one_pass_deterministic_order(self) -> None:
        a = analyze_rewrite_one_pass("(x + 0) + (0 + y)")
        b = analyze_rewrite_one_pass("(x + 0) + (0 + y)")
        self.assertEqual(a["applied_rules"], b["applied_rules"])

    def test_rewrite_n_passes_zero_passes(self) -> None:
        result = analyze_rewrite_n_passes("x + 0", max_passes=0)
        self.assertEqual(result["status"], "unchanged")
        self.assertFalse(result["changed"])
        self.assertEqual(result["before"], "x + 0")
        self.assertEqual(result["after"], "x + 0")
        self.assertEqual(result["passes_executed"], 0)
        self.assertEqual(result["stopped_reason"], "max_passes_zero")
        self.assertEqual(result["applied_rules"], [])

    def test_rewrite_n_passes_accepts_zero(self) -> None:
        node = parse_expression("x + 0")
        result = rewrite_n_passes(node, max_passes=0)
        self.assertEqual(result["status"], "unchanged")
        self.assertFalse(result["changed"])
        self.assertEqual(result["stopped_reason"], "max_passes_zero")

    def test_rewrite_n_passes_negative_limit_rejected(self) -> None:
        result = analyze_rewrite_n_passes("x + 0", max_passes=-1)
        self.assertEqual(result["status"], "invalid_limit")
        self.assertFalse(result["changed"])
        self.assertEqual(result["stopped_reason"], "invalid_limit")
        self.assertEqual(result["applied_rules"], [])

    def test_rewrite_n_passes_above_hard_limit_rejected(self) -> None:
        result = analyze_rewrite_n_passes("x + 0", max_passes=11)
        self.assertEqual(result["status"], "invalid_limit")
        self.assertFalse(result["changed"])
        self.assertEqual(result["stopped_reason"], "invalid_limit")

    def test_rewrite_n_passes_rejects_hard_max_plus_one(self) -> None:
        node = parse_expression("x + 0")
        result = rewrite_n_passes(node, max_passes=11)
        self.assertEqual(result["status"], "invalid_limit")
        self.assertFalse(result["changed"])
        self.assertEqual(result["stopped_reason"], "invalid_limit")

    def test_rewrite_n_passes_accepts_hard_max(self) -> None:
        node = parse_expression("x + 0")
        result = rewrite_n_passes(node, max_passes=10)
        self.assertNotEqual(result["status"], "invalid_limit")
        self.assertEqual(result["max_passes"], 10)

    def test_rewrite_n_passes_single_pass(self) -> None:
        result = analyze_rewrite_n_passes("(x + 0) * 1", max_passes=1)
        self.assertEqual(result["status"], "rewritten")
        self.assertEqual(result["after"], "x")
        self.assertEqual(result["passes_executed"], 1)

    def test_rewrite_n_passes_stops_when_no_change(self) -> None:
        result = analyze_rewrite_n_passes("x + 1", max_passes=3)
        self.assertEqual(result["status"], "unchanged")
        self.assertEqual(result["stopped_reason"], "no_change")
        self.assertEqual(result["passes_executed"], 1)
        self.assertEqual(result["applied_rules"], [])

    def test_rewrite_n_passes_multiple_passes_needed_case(self) -> None:
        result = analyze_rewrite_n_passes("((x + 0) * 1) + 0", max_passes=3)
        self.assertEqual(result["status"], "rewritten")
        self.assertEqual(result["after"], "x")
        # With current rules and post-order one-pass this case is solved in one pass.
        self.assertEqual(result["passes_executed"], 2)
        self.assertEqual(
            [item["rule_id"] for item in result["applied_rules"]],
            ["additive_identity_right", "multiplicative_identity_right", "additive_identity_right"],
        )

    def test_rewrite_n_passes_trace_contains_pass_index(self) -> None:
        result = analyze_rewrite_n_passes("(x + 0) * 1", max_passes=3)
        matched = [
            step
            for step in result["trace"]
            if isinstance(step, dict) and step.get("step") == "apply_rewrite_rule_once" and step.get("status") == "matched"
        ]
        self.assertTrue(matched)
        self.assertTrue(all(isinstance(step.get("pass_index"), int) for step in matched))

    def test_rewrite_n_passes_trace_entries_have_required_fields(self) -> None:
        result = analyze_rewrite_n_passes("(x + 0) * 1", max_passes=3)
        matched = [
            step
            for step in result["trace"]
            if isinstance(step, dict) and step.get("step") == "apply_rewrite_rule_once" and step.get("status") == "matched"
        ]
        self.assertTrue(matched)
        for step in matched:
            self.assertIn("step", step)
            self.assertIn("status", step)
            self.assertIn("rule_id", step)
            self.assertIn("version", step)
            self.assertIn("pass_index", step)
            self.assertIn("before", step)
            self.assertIn("after", step)

    def test_rewrite_n_passes_pass_index_is_positive_int(self) -> None:
        result = analyze_rewrite_n_passes("(x + 0) * 1", max_passes=3)
        matched = [
            step
            for step in result["trace"]
            if isinstance(step, dict) and step.get("step") == "apply_rewrite_rule_once" and step.get("status") == "matched"
        ]
        self.assertTrue(all(isinstance(step["pass_index"], int) and step["pass_index"] >= 1 for step in matched))

    def test_rewrite_n_passes_trace_contains_rule_versions(self) -> None:
        result = analyze_rewrite_n_passes("(x + 0) * 1", max_passes=3)
        matched = [
            step
            for step in result["trace"]
            if isinstance(step, dict) and step.get("step") == "apply_rewrite_rule_once" and step.get("status") == "matched"
        ]
        self.assertTrue(all(step.get("rule_id") and step.get("version") for step in matched))

    def test_rewrite_n_passes_applied_rules_match_trace_order(self) -> None:
        result = analyze_rewrite_n_passes("((x + 0) * 1) + 0", max_passes=3)
        trace_rules = [
            {"pass_index": step["pass_index"], "rule_id": step["rule_id"], "version": step["version"]}
            for step in result.get("trace", [])
            if isinstance(step, dict) and step.get("step") == "apply_rewrite_rule_once" and step.get("status") == "matched"
        ]
        self.assertEqual(result["applied_rules"], trace_rules)

    def test_rewrite_n_passes_invalid_limit_has_no_applied_rules(self) -> None:
        node = parse_expression("x + 0")
        result = rewrite_n_passes(node, max_passes=11)
        self.assertEqual(result["status"], "invalid_limit")
        self.assertEqual(result["applied_rules"], [])

    def test_rewrite_n_passes_zero_passes_has_no_applied_rules(self) -> None:
        node = parse_expression("x + 0")
        result = rewrite_n_passes(node, max_passes=0)
        self.assertEqual(result["status"], "unchanged")
        self.assertEqual(result["applied_rules"], [])

    def test_rewrite_n_passes_component_versions_contains_profile(self) -> None:
        result = analyze_rewrite_n_passes("x + 0", max_passes=3)
        self.assertTrue(
            any(
                v.get("component_id") == "rewrite_n_passes_mvp" and v.get("version") == "v1"
                for v in result.get("component_versions", [])
                if isinstance(v, dict)
            )
        )

    def test_analyze_rewrite_n_passes_invalid_input(self) -> None:
        result = analyze_rewrite_n_passes("sin(x)", max_passes=3)
        self.assertEqual(result["status"], "invalid_input")
        self.assertFalse(result["changed"])

    def test_analyze_rewrite_n_passes_invalid_limit(self) -> None:
        result = analyze_rewrite_n_passes("x + 0", max_passes=999)
        self.assertEqual(result["status"], "invalid_limit")

    def test_rewrite_n_passes_rejects_float_limit(self) -> None:
        result = analyze_rewrite_n_passes("x + 0", max_passes=1.5)
        self.assertEqual(result["status"], "invalid_limit")
        self.assertEqual(result["stopped_reason"], "invalid_limit")
        self.assertEqual(result["trace"][-1].get("reason"), "MAX_PASSES_TYPE_INVALID")

    def test_rewrite_n_passes_rejects_string_limit(self) -> None:
        result = analyze_rewrite_n_passes("x + 0", max_passes="3")
        self.assertEqual(result["status"], "invalid_limit")
        self.assertEqual(result["stopped_reason"], "invalid_limit")
        self.assertEqual(result["trace"][-1].get("reason"), "MAX_PASSES_TYPE_INVALID")

    def test_rewrite_n_passes_rejects_none_limit(self) -> None:
        result = analyze_rewrite_n_passes("x + 0", max_passes=None)
        self.assertEqual(result["status"], "invalid_limit")
        self.assertEqual(result["stopped_reason"], "invalid_limit")
        self.assertEqual(result["trace"][-1].get("reason"), "MAX_PASSES_TYPE_INVALID")

    def test_rewrite_n_passes_rejects_bool_true_limit(self) -> None:
        result = analyze_rewrite_n_passes("x + 0", max_passes=True)
        self.assertEqual(result["status"], "invalid_limit")
        self.assertEqual(result["stopped_reason"], "invalid_limit")
        self.assertEqual(result["trace"][-1].get("reason"), "MAX_PASSES_TYPE_INVALID")

    def test_rewrite_n_passes_rejects_bool_false_limit(self) -> None:
        result = analyze_rewrite_n_passes("x + 0", max_passes=False)
        self.assertEqual(result["status"], "invalid_limit")
        self.assertEqual(result["stopped_reason"], "invalid_limit")
        self.assertEqual(result["trace"][-1].get("reason"), "MAX_PASSES_TYPE_INVALID")

    def test_analyze_rewrite_n_passes_rejects_float_limit(self) -> None:
        result = analyze_rewrite_n_passes("x + 0", max_passes=1.5)
        self.assertEqual(result["status"], "invalid_limit")

    def test_analyze_rewrite_n_passes_rejects_string_limit(self) -> None:
        result = analyze_rewrite_n_passes("x + 0", max_passes="3")
        self.assertEqual(result["status"], "invalid_limit")

    def test_analyze_rewrite_n_passes_accepts_hard_max(self) -> None:
        result = analyze_rewrite_n_passes("x + 0", max_passes=10)
        self.assertNotEqual(result["status"], "invalid_limit")
        self.assertEqual(result["max_passes"], 10)

    def test_analyze_rewrite_n_passes_rejects_hard_max_plus_one(self) -> None:
        result = analyze_rewrite_n_passes("x + 0", max_passes=11)
        self.assertEqual(result["status"], "invalid_limit")

    def test_rewrite_n_passes_does_not_mutate_input_node(self) -> None:
        node = parse_expression("(x + 0) * 1")
        before = expression_to_dict(node)
        _ = rewrite_n_passes(node, max_passes=3)
        after = expression_to_dict(node)
        self.assertEqual(before, after)

    def test_rewrite_n_passes_status_consistent_when_rewritten(self) -> None:
        node = parse_expression("(x + 0) * 1")
        result = rewrite_n_passes(node, max_passes=1)
        self.assertTrue(result["changed"])
        self.assertEqual(result["status"], "rewritten")

    def test_rewrite_n_passes_status_consistent_when_unchanged(self) -> None:
        node = parse_expression("x + 1")
        result = rewrite_n_passes(node, max_passes=3)
        self.assertFalse(result["changed"])
        self.assertEqual(result["status"], "unchanged")

    def test_rewrite_n_passes_status_consistent_when_invalid_limit(self) -> None:
        node = parse_expression("x + 0")
        result = rewrite_n_passes(node, max_passes=-1)
        self.assertFalse(result["changed"])
        self.assertEqual(result["status"], "invalid_limit")
        self.assertEqual(result["stopped_reason"], "invalid_limit")

    def test_rewrite_n_passes_status_consistent_when_zero_passes(self) -> None:
        node = parse_expression("x + 0")
        result = rewrite_n_passes(node, max_passes=0)
        self.assertFalse(result["changed"])
        self.assertEqual(result["status"], "unchanged")
        self.assertEqual(result["stopped_reason"], "max_passes_zero")

    def test_existing_rewrite_one_pass_still_works(self) -> None:
        result = analyze_rewrite_one_pass("(x + 0) * 1")
        self.assertEqual(result["status"], "rewritten")
        self.assertEqual(result["after"], "x")

    def test_existing_rewrite_once_still_works(self) -> None:
        result = analyze_rewrite_once("x + 0")
        self.assertEqual(result["status"], "rewritten")
        self.assertEqual(result["after"], "x")


if __name__ == "__main__":
    unittest.main()
