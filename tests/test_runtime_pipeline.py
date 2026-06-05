import unittest

from bruce.core import process_query
from bruce.runtime_pipeline import process_goal_search_text


class TestRuntimePipeline(unittest.TestCase):
    def test_invalid_input_none_safe_shutdown(self) -> None:
        result = process_goal_search_text(None)  # type: ignore[arg-type]
        self.assertEqual(result["status"], "safe_shutdown")
        self.assertEqual(result["trace"]["failed_at"], "input_validation")
        self.assertEqual(result["trace"]["safe_shutdown_reason"], "RUNTIME_PIPELINE_INVALID_INPUT")
        self.assertEqual(result["trace"]["error"]["code"], "RUNTIME_PIPELINE_INVALID_INPUT")

    def test_invalid_input_number_safe_shutdown(self) -> None:
        result = process_goal_search_text(123)  # type: ignore[arg-type]
        self.assertEqual(result["status"], "safe_shutdown")
        self.assertEqual(result["trace"]["failed_at"], "input_validation")
        self.assertEqual(result["trace"]["safe_shutdown_reason"], "RUNTIME_PIPELINE_INVALID_INPUT")

    def test_invalid_input_list_safe_shutdown(self) -> None:
        result = process_goal_search_text(["x"])  # type: ignore[arg-type]
        self.assertEqual(result["status"], "safe_shutdown")
        self.assertEqual(result["trace"]["failed_at"], "input_validation")
        self.assertEqual(result["trace"]["safe_shutdown_reason"], "RUNTIME_PIPELINE_INVALID_INPUT")

    def test_invalid_solver_options_type_safe_shutdown(self) -> None:
        result = process_goal_search_text("rechne von 1 bis 15", solver_options=["bad"])  # type: ignore[arg-type]
        self.assertEqual(result["status"], "safe_shutdown")
        self.assertEqual(result["trace"]["failed_at"], "solver_options_validation")
        self.assertEqual(result["trace"]["safe_shutdown_reason"], "RUNTIME_PIPELINE_INVALID_OPTIONS")
        self.assertEqual(result["trace"]["error"]["code"], "RUNTIME_PIPELINE_INVALID_OPTIONS")
        self.assertEqual(result["trace"]["verification"]["status"], "not_reached")
        self.assertEqual(result["trace"]["claim_scope"], "no_claim_safe_shutdown")

    def test_success_goal_search_pipeline(self) -> None:
        result = process_goal_search_text("rechne von 1 bis 15")
        self.assertEqual(result["status"], "success")
        trace = result["trace"]
        self.assertEqual(trace["pipeline"], "goal_search")
        self.assertEqual(trace["status"], "success")
        self.assertIn("language_adapter", trace)
        self.assertIn("task_spec_validation", trace)
        self.assertIn("goal_search_solver", trace)
        self.assertEqual(result["solver_result"]["result"], 15)

    def test_goal_search_pipeline_all_policy_trace_fields(self) -> None:
        result = process_goal_search_text(
            "rechne von 1 bis 15",
            solver_options={"solution_policy": "all", "max_solutions": 10},
        )
        self.assertIn(result["status"], ("success", "partial"))
        trace_solver = result["trace"]["goal_search_solver"]
        self.assertIn(trace_solver["solution_policy"], ("all", "all_within_limits"))
        self.assertIsInstance(trace_solver["solutions_found"], int)
        self.assertIn("complete", trace_solver)

    def test_goal_search_pipeline_max_solutions_partial(self) -> None:
        result = process_goal_search_text(
            "rechne von 1 bis 15",
            solver_options={"solution_policy": "all", "max_solutions": 1},
        )
        self.assertEqual(result["status"], "partial")
        self.assertEqual(result["trace"]["goal_search_solver"]["reason"], "MAX_SOLUTIONS_REACHED")
        self.assertFalse(result["trace"]["goal_search_solver"]["complete"])

    def test_no_match_safe_shutdown(self) -> None:
        result = process_goal_search_text("erkläre mir gravitation")
        self.assertEqual(result["status"], "safe_shutdown")
        self.assertEqual(result["trace"]["failed_at"], "language_adapter")
        self.assertEqual(result["trace"]["safe_shutdown_reason"], "LANGUAGE_ADAPTER_NO_MATCH")
        self.assertEqual(result["trace"]["error"]["code"], "LANGUAGE_ADAPTER_NO_MATCH")

    def test_invalid_task_spec_from_language_safe_shutdown(self) -> None:
        result = process_goal_search_text("rechne von -1 bis 15")
        self.assertEqual(result["status"], "safe_shutdown")
        self.assertEqual(result["trace"]["failed_at"], "task_spec_validation")
        self.assertEqual(result["trace"]["safe_shutdown_reason"], "TASK_SPEC_INVALID")
        self.assertEqual(result["trace"]["error"]["code"], "TASK_SPEC_INVALID")

    def test_visited_limit_partial(self) -> None:
        result = process_goal_search_text("rechne von 1 bis 15", solver_options={"max_visited_states": 1, "solution_policy": "all"})
        self.assertEqual(result["status"], "partial")
        self.assertEqual(result["solver_result"]["reason"], "SEARCH_VISITED_STATE_LIMIT_REACHED")

    def test_existing_math_pipeline_still_works(self) -> None:
        result = process_query("Was ist 17 mal 38?")
        self.assertEqual(result["trace"]["status"], "success")
        self.assertEqual(result["trace"]["result"], 646)

    def test_existing_safe_shutdown_still_works(self) -> None:
        result = process_query("Erzaehl mir was ueber Sterne.")
        self.assertEqual(result["trace"]["status"], "safe_shutdown")


if __name__ == "__main__":
    unittest.main()
