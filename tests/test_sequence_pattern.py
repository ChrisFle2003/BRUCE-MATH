import math
import unittest

from bruce.core import process_query
from bruce.known_solution_optimizer import optimize_known_solution
from bruce.sequence_pattern import SEQUENCE_PATTERN_ERROR_CODES, analyze_sequence


class TestSequencePattern(unittest.TestCase):
    def test_arithmetic_sequence_positive(self) -> None:
        result = analyze_sequence([5, 10, 15, 20], options={"next_values": 3})
        self.assertEqual(result["status"], "matched")
        self.assertEqual(result["pattern_type"], "arithmetic")
        self.assertEqual(result["next_values"], [25, 30, 35])
        self.assertEqual(result["formula"], "a_n = 5n")
        self.assertIn("component_versions", result)
        self.assertTrue(
            any(
                v.get("component_id") == "sequence_pattern_v2" and v.get("version") == "v2"
                for v in result["component_versions"]
            )
        )

    def test_arithmetic_sequence_negative_difference(self) -> None:
        result = analyze_sequence([10, 7, 4, 1], options={"next_values": 3})
        self.assertEqual(result["status"], "matched")
        self.assertEqual(result["pattern_type"], "arithmetic")
        self.assertEqual(result["next_values"], [-2, -5, -8])

    def test_geometric_sequence_integer_ratio(self) -> None:
        result = analyze_sequence([2, 4, 8, 16], options={"next_values": 3})
        self.assertEqual(result["status"], "matched")
        self.assertEqual(result["pattern_type"], "geometric")
        self.assertEqual(result["next_values"], [32, 64, 128])

    def test_geometric_sequence_fraction_ratio(self) -> None:
        result = analyze_sequence([100, 50, 25], options={"next_values": 3})
        self.assertEqual(result["status"], "matched")
        self.assertEqual(result["pattern_type"], "geometric")
        self.assertEqual(result["next_values"], [12.5, 6.25, 3.125])

    def test_square_numbers(self) -> None:
        result = analyze_sequence([1, 4, 9, 16, 25], options={"next_values": 3})
        self.assertEqual(result["status"], "matched")
        self.assertEqual(result["pattern_type"], "quadratic")
        self.assertEqual(result["next_values"], [36, 49, 64])

    def test_triangular_numbers(self) -> None:
        result = analyze_sequence([1, 3, 6, 10, 15], options={"next_values": 3})
        self.assertEqual(result["status"], "matched")
        self.assertEqual(result["pattern_type"], "quadratic")
        self.assertEqual(result["next_values"], [21, 28, 36])

    def test_constant_sequence(self) -> None:
        result = analyze_sequence([7, 7, 7, 7], options={"next_values": 3})
        self.assertEqual(result["status"], "matched")
        self.assertEqual(result["pattern_type"], "constant")
        self.assertEqual(result["next_values"], [7, 7, 7])

    def test_invalid_empty_sequence(self) -> None:
        result = analyze_sequence([])
        self.assertEqual(result["status"], "invalid_input")
        self.assertEqual(result["reason"], SEQUENCE_PATTERN_ERROR_CODES["EMPTY"])

    def test_invalid_non_numeric_sequence(self) -> None:
        result = analyze_sequence([5, "x", 15])
        self.assertEqual(result["status"], "invalid_input")
        self.assertEqual(result["reason"], SEQUENCE_PATTERN_ERROR_CODES["NON_NUMERIC"])

    def test_next_values_zero(self) -> None:
        result = analyze_sequence([5, 10, 15], options={"next_values": 0})
        self.assertEqual(result["status"], "matched")
        self.assertEqual(result["next_values"], [])

    def test_next_values_limit_above_50(self) -> None:
        result = analyze_sequence([5, 10, 15], options={"next_values": 51})
        self.assertEqual(result["status"], "invalid_input")
        self.assertEqual(result["reason"], SEQUENCE_PATTERN_ERROR_CODES["INVALID_OPTIONS"])

    def test_invalid_none_input(self) -> None:
        result = analyze_sequence(None)
        self.assertEqual(result["status"], "invalid_input")
        self.assertEqual(result["reason"], SEQUENCE_PATTERN_ERROR_CODES["NOT_LIST"])

    def test_invalid_string_input(self) -> None:
        result = analyze_sequence("5,10,15")
        self.assertEqual(result["status"], "invalid_input")
        self.assertEqual(result["reason"], SEQUENCE_PATTERN_ERROR_CODES["NOT_LIST"])

    def test_invalid_too_short(self) -> None:
        result = analyze_sequence([5])
        self.assertEqual(result["status"], "invalid_input")
        self.assertEqual(result["reason"], SEQUENCE_PATTERN_ERROR_CODES["TOO_SHORT"])

    def test_invalid_nan(self) -> None:
        result = analyze_sequence([1, math.nan, 3])
        self.assertEqual(result["status"], "invalid_input")

    def test_invalid_infinity(self) -> None:
        result = analyze_sequence([1, math.inf, 3])
        self.assertEqual(result["status"], "invalid_input")

    def test_invalid_too_long(self) -> None:
        seq = list(range(101))
        result = analyze_sequence(seq)
        self.assertEqual(result["status"], "invalid_input")
        self.assertEqual(result["reason"], SEQUENCE_PATTERN_ERROR_CODES["TOO_LONG"])

    def test_no_match(self) -> None:
        result = analyze_sequence([2, 5, 11, 23], options={"next_values": 3})
        self.assertIn(result["status"], ("no_match", "matched"))
        if result["status"] == "no_match":
            self.assertEqual(result["next_values"], [])

    def test_trace_structure_present(self) -> None:
        result = analyze_sequence([5, 10, 15, 20])
        self.assertIn("trace", result)
        self.assertIn("trace_meta", result)
        self.assertEqual(result["trace_meta"]["pipeline"], "sequence_pattern")
        self.assertEqual(result["trace_meta"]["status"], "success")
        self.assertTrue(isinstance(result["trace"], list))
        self.assertTrue(any(step.get("step") == "parse_sequence" for step in result["trace"] if isinstance(step, dict)))
        self.assertTrue(
            any(
                step.get("step") == "component_version"
                and step.get("component_id") == "sequence_pattern_v2"
                and step.get("version") == "v2"
                for step in result["trace"]
                if isinstance(step, dict)
            )
        )

    def test_invalid_trace_meta_safe_shutdown(self) -> None:
        result = analyze_sequence([5])
        self.assertEqual(result["status"], "invalid_input")
        self.assertEqual(result["trace_meta"]["status"], "safe_shutdown")
        self.assertEqual(result["trace_meta"]["error"]["code"], SEQUENCE_PATTERN_ERROR_CODES["TOO_SHORT"])
        self.assertEqual(result["trace_meta"]["failed_at"], "input_validation")

    def test_regression_core_pipeline(self) -> None:
        result = process_query("Was ist 17 mal 38?")
        self.assertEqual(result["trace"]["status"], "success")
        self.assertEqual(result["trace"]["result"], 646)

    def test_regression_known_solution_optimizer(self) -> None:
        spec = {
            "subject": "math",
            "intent": "known_solution_optimization",
            "problem_id": "toy.proof.shortening.001",
            "start": "A",
            "target": "D",
            "known_solution": [
                {"step_id": "S1", "from": "A", "to": "B", "rule": "R_AB"},
                {"step_id": "S2", "from": "B", "to": "C", "rule": "R_BC"},
                {"step_id": "S3", "from": "C", "to": "D", "rule": "R_CD"},
            ],
            "rewrite_rules": [
                {"rule_id": "R_AB", "from": "A", "to": "B"},
                {"rule_id": "R_BC", "from": "B", "to": "C"},
                {"rule_id": "R_CD", "from": "C", "to": "D"},
                {"rule_id": "R_AC", "from": "A", "to": "C"},
            ],
            "optimization_goal": "minimize_steps",
            "limits": {"max_steps": 5, "max_paths": 100, "max_visited_states": 1000},
        }
        result = optimize_known_solution(spec)
        self.assertEqual(result["status"], "improved")


if __name__ == "__main__":
    unittest.main()
