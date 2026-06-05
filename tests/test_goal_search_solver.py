import unittest

from bruce.core import process_query
from bruce.goal_search_solver import build_goal_search_solver_trace, solve_goal_search


class TestGoalSearchSolver(unittest.TestCase):
    def test_error_when_task_spec_is_none(self) -> None:
        result = solve_goal_search(None)  # type: ignore[arg-type]
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["reason"], "TASK_SPEC_INVALID")
        self.assertEqual(result["task_spec_validation"]["status"], "error")
        self.assertTrue(
            any(err.get("code") == "TASK_SPEC_NOT_OBJECT" for err in result["task_spec_validation"].get("errors", []))
        )

    def test_error_when_task_spec_is_string(self) -> None:
        result = solve_goal_search("bad")  # type: ignore[arg-type]
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["reason"], "TASK_SPEC_INVALID")
        self.assertEqual(result["task_spec_validation"]["status"], "error")
        self.assertTrue(
            any(err.get("code") == "TASK_SPEC_NOT_OBJECT" for err in result["task_spec_validation"].get("errors", []))
        )

    def test_error_when_task_spec_is_list(self) -> None:
        result = solve_goal_search(["x"])  # type: ignore[arg-type]
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["reason"], "TASK_SPEC_INVALID")
        self.assertEqual(result["task_spec_validation"]["status"], "error")
        self.assertTrue(
            any(err.get("code") == "TASK_SPEC_NOT_OBJECT" for err in result["task_spec_validation"].get("errors", []))
        )

    def test_policy_first_returns_one_solution(self) -> None:
        result = solve_goal_search(
            {
                "subject": "math",
                "intent": "goal_search",
                "start": 1,
                "target": 15,
                "max_steps": 10,
            },
            solver_options={"solution_policy": "first"},
        )
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["solution_policy"], "first")
        self.assertEqual(result["solutions_found"], 1)
        self.assertEqual(result["result"], 15)
        self.assertEqual(len(result["solutions"]), 1)

    def test_policy_shortest_returns_minimal_depth_solution(self) -> None:
        result = solve_goal_search(
            {
                "subject": "math",
                "intent": "goal_search",
                "start": 1,
                "target": 15,
                "max_steps": 3,
            },
            solver_options={"solution_policy": "shortest"},
        )
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["solution_policy"], "shortest")
        self.assertEqual(result["steps_used"], 1)

    def test_policy_all_returns_multiple_solutions(self) -> None:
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
        self.assertEqual(result["solution_policy"], "all_within_limits")
        self.assertGreaterEqual(result["solutions_found"], 4)
        self.assertTrue(all("solution_id" in item for item in result["solutions"]))
        rendered_solutions = [
            "; ".join(step.get("expression", "") for step in solution.get("steps", []) if isinstance(step, dict))
            for solution in result["solutions"]
            if isinstance(solution, dict)
        ]
        self.assertTrue(
            "1 * 3 = 3; 3 * 5 = 15" in rendered_solutions or "1 * 5 = 5; 5 * 3 = 15" in rendered_solutions
        )

    def test_max_solutions_limit_causes_partial(self) -> None:
        result = solve_goal_search(
            {
                "subject": "math",
                "intent": "goal_search",
                "start": 1,
                "target": 15,
                "max_steps": 5,
            },
            solver_options={"solution_policy": "all", "max_solutions": 1},
        )
        self.assertEqual(result["status"], "partial")
        self.assertEqual(result["reason"], "MAX_SOLUTIONS_REACHED")
        self.assertFalse(result["complete"])

    def test_visited_state_limit_causes_partial(self) -> None:
        result = solve_goal_search(
            {
                "subject": "math",
                "intent": "goal_search",
                "start": 1,
                "target": 15,
                "max_steps": 10,
            },
            solver_options={"solution_policy": "all", "max_visited_states": 1},
        )
        self.assertEqual(result["status"], "partial")
        self.assertEqual(result["reason"], "SEARCH_VISITED_STATE_LIMIT_REACHED")
        self.assertFalse(result["complete"])

    def test_time_limited_policy_can_return_partial(self) -> None:
        result = solve_goal_search(
            {
                "subject": "math",
                "intent": "goal_search",
                "start": 1,
                "target": 15,
                "max_steps": 10,
            },
            solver_options={"solution_policy": "time_limited", "time_limit_seconds": 1e-9, "max_solutions": 1000},
        )
        self.assertEqual(result["status"], "partial")
        self.assertEqual(result["reason"], "SEARCH_TIME_LIMIT_REACHED")
        self.assertFalse(result["complete"])

    def test_pruning_summary_contains_expected_keys(self) -> None:
        result = solve_goal_search(
            {
                "subject": "math",
                "intent": "goal_search",
                "start": 1,
                "target": 15,
                "max_steps": 2,
                "allowed_operations": ["subtract", "divide", "multiply", "add"],
            },
            solver_options={"solution_policy": "all", "max_solutions": 10},
        )
        summary = result["pruning_summary"]
        self.assertIn("MAX_STEPS_REACHED", summary)
        self.assertIn("STATE_ALREADY_VISITED", summary)
        self.assertIn("NEGATIVE_STATE_NOT_ALLOWED", summary)
        self.assertIn("NON_INTEGER_DIVISION_SKIPPED", summary)

    def test_deterministic_same_input_same_result(self) -> None:
        task_spec = {
            "subject": "math",
            "intent": "goal_search",
            "start": 1,
            "target": 15,
            "max_steps": 2,
        }
        options = {"solution_policy": "all", "max_solutions": 10}
        first = solve_goal_search(task_spec, solver_options=options)
        second = solve_goal_search(task_spec, solver_options=options)
        self.assertEqual(first, second)

    def test_trace_helper(self) -> None:
        result = solve_goal_search(
            {
                "subject": "math",
                "intent": "goal_search",
                "start": 1,
                "target": 15,
                "max_steps": 10,
            },
            solver_options={"solution_policy": "first"},
        )
        trace_block = build_goal_search_solver_trace(result)
        self.assertEqual(trace_block["goal_search_solver"]["status"], result["status"])
        self.assertEqual(trace_block["goal_search_solver"]["start"], 1)
        self.assertEqual(trace_block["goal_search_solver"]["target"], 15)
        self.assertEqual(trace_block["goal_search_solver"]["solution_policy"], "first")

    def test_existing_math_pipeline_still_works(self) -> None:
        result = process_query("Was ist 17 mal 38?")
        self.assertEqual(result["trace"]["status"], "success")
        self.assertEqual(result["trace"]["result"], 646)

    def test_existing_safe_shutdown_still_works(self) -> None:
        result = process_query("Erzaehl mir was ueber Sterne.")
        self.assertEqual(result["trace"]["status"], "safe_shutdown")


if __name__ == "__main__":
    unittest.main()
