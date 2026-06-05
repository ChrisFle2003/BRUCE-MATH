import copy
import unittest

from bruce.core import process_query
from bruce.goal_search_solver import solve_goal_search
from bruce.known_solution import KNOWN_SOLUTION_ERROR_CODES, validate_known_solution_spec
from bruce.known_solution_optimizer import optimize_known_solution


def _toy_spec() -> dict:
    return {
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
        "limits": {
            "max_steps": 5,
            "max_paths": 100,
            "max_visited_states": 1000,
        },
    }


class TestKnownSolutionOptimizer(unittest.TestCase):
    def test_validate_valid_toy_spec(self) -> None:
        result = validate_known_solution_spec(_toy_spec())
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["errors"], [])

    def test_validate_not_object(self) -> None:
        result = validate_known_solution_spec(None)
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["errors"][0]["code"], KNOWN_SOLUTION_ERROR_CODES["NOT_OBJECT"])

    def test_validate_missing_start(self) -> None:
        spec = _toy_spec()
        del spec["start"]
        result = validate_known_solution_spec(spec)
        self.assertEqual(result["status"], "error")
        self.assertTrue(any(err["field"] == "start" for err in result["errors"]))

    def test_validate_missing_target(self) -> None:
        spec = _toy_spec()
        del spec["target"]
        result = validate_known_solution_spec(spec)
        self.assertEqual(result["status"], "error")
        self.assertTrue(any(err["field"] == "target" for err in result["errors"]))

    def test_validate_missing_rewrite_rules(self) -> None:
        spec = _toy_spec()
        del spec["rewrite_rules"]
        result = validate_known_solution_spec(spec)
        self.assertEqual(result["status"], "error")
        self.assertTrue(any(err["field"] == "rewrite_rules" for err in result["errors"]))

    def test_validate_broken_known_solution_chain(self) -> None:
        spec = _toy_spec()
        spec["known_solution"][1]["from"] = "X"
        result = validate_known_solution_spec(spec)
        self.assertEqual(result["status"], "error")
        self.assertTrue(any(err["code"] == KNOWN_SOLUTION_ERROR_CODES["BROKEN_CHAIN"] for err in result["errors"]))

    def test_validate_unknown_rule_in_known_solution(self) -> None:
        spec = _toy_spec()
        spec["known_solution"][1]["rule"] = "R_UNKNOWN"
        result = validate_known_solution_spec(spec)
        self.assertEqual(result["status"], "error")
        self.assertTrue(any(err["code"] == KNOWN_SOLUTION_ERROR_CODES["UNKNOWN_RULE"] for err in result["errors"]))

    def test_validate_unsupported_optimization_goal(self) -> None:
        spec = _toy_spec()
        spec["optimization_goal"] = "minimize_symbols"
        result = validate_known_solution_spec(spec)
        self.assertEqual(result["status"], "error")
        self.assertTrue(
            any(
                err["code"] == KNOWN_SOLUTION_ERROR_CODES["UNSUPPORTED_OPTIMIZATION_GOAL"]
                for err in result["errors"]
            )
        )

    def test_validate_invalid_limits(self) -> None:
        spec = _toy_spec()
        spec["limits"]["max_paths"] = 1_000_000_000
        result = validate_known_solution_spec(spec)
        self.assertEqual(result["status"], "error")
        self.assertTrue(any(err["code"] == KNOWN_SOLUTION_ERROR_CODES["INVALID_LIMIT"] for err in result["errors"]))

    def test_optimizer_finds_improvement(self) -> None:
        result = optimize_known_solution(_toy_spec())
        self.assertEqual(result["status"], "improved")
        self.assertTrue(result["known_solution_valid"])
        self.assertTrue(result["optimized_solution_valid"])
        self.assertEqual(result["known_cost"]["steps"], 3)
        self.assertEqual(result["optimized_cost"]["steps"], 2)
        self.assertEqual(result["improvement"]["steps_saved"], 1)
        self.assertEqual(result["optimized_solution"], ["A -> C", "C -> D"])

    def test_optimizer_no_improvement(self) -> None:
        spec = _toy_spec()
        spec["known_solution"] = [
            {"step_id": "S1", "from": "A", "to": "C", "rule": "R_AC"},
            {"step_id": "S2", "from": "C", "to": "D", "rule": "R_CD"},
        ]
        result = optimize_known_solution(spec)
        self.assertEqual(result["status"], "no_improvement")
        self.assertEqual(result["known_cost"]["steps"], 2)
        self.assertEqual(result["optimized_cost"]["steps"], 2)
        self.assertEqual(result["improvement"]["steps_saved"], 0)

    def test_optimizer_not_found(self) -> None:
        spec = _toy_spec()
        spec["limits"]["max_steps"] = 1
        result = optimize_known_solution(spec)
        self.assertEqual(result["status"], "not_found")
        self.assertEqual(result["reason"], KNOWN_SOLUTION_ERROR_CODES["NO_PATH_FOUND"])

    def test_optimizer_limit_partial(self) -> None:
        spec = _toy_spec()
        spec["limits"]["max_visited_states"] = 1
        result = optimize_known_solution(spec)
        self.assertEqual(result["status"], "partial")
        self.assertEqual(result["reason"], KNOWN_SOLUTION_ERROR_CODES["LIMIT_REACHED"])

    def test_optimizer_deterministic(self) -> None:
        spec = _toy_spec()
        first = optimize_known_solution(copy.deepcopy(spec))
        second = optimize_known_solution(copy.deepcopy(spec))
        first_without_trace = dict(first)
        second_without_trace = dict(second)
        first_trace = first_without_trace.pop("trace")
        second_trace = second_without_trace.pop("trace")
        self.assertEqual(first_without_trace, second_without_trace)
        self.assertNotEqual(first_trace["trace_id"], second_trace["trace_id"])
        self.assertEqual(first_trace["pipeline"], "known_solution_optimizer")

    def test_optimizer_error_for_invalid_spec(self) -> None:
        result = optimize_known_solution("bad")
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["reason"], KNOWN_SOLUTION_ERROR_CODES["NOT_OBJECT"])
        self.assertEqual(result["trace"]["status"], "safe_shutdown")
        self.assertEqual(result["trace"]["error"]["code"], KNOWN_SOLUTION_ERROR_CODES["NOT_OBJECT"])

    def test_regression_process_query_still_works(self) -> None:
        result = process_query("Was ist 17 mal 38?")
        self.assertEqual(result["trace"]["status"], "success")
        self.assertEqual(result["trace"]["result"], 646)

    def test_regression_goal_search_still_works(self) -> None:
        result = solve_goal_search(
            {
                "subject": "math",
                "intent": "goal_search",
                "start": 1,
                "target": 15,
                "max_steps": 2,
            },
            solver_options={"solution_policy": "all", "max_solutions": 20},
        )
        self.assertIn(result["status"], ("success", "partial"))


if __name__ == "__main__":
    unittest.main()
