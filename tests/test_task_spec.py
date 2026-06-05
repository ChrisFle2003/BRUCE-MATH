import unittest

from bruce.core import process_query
from bruce.task_spec import TASK_SPEC_ERROR_CODES, build_task_spec_validation_trace, validate_task_spec


class TestTaskSpec(unittest.TestCase):
    def test_valid_math_goal_search_with_defaults(self) -> None:
        result = validate_task_spec(
            {
                "subject": "math",
                "intent": "goal_search",
                "start": 1,
                "target": 15,
                "max_steps": 10,
            }
        )
        self.assertEqual(result["status"], "ok")
        normalized = result["normalized_task_spec"]
        assert normalized is not None
        self.assertEqual(normalized["allowed_operations"], ["add", "subtract", "multiply", "divide"])
        self.assertEqual(normalized["constraints"], {"integer_only": True, "allow_negative": False})

    def test_valid_math_goal_search_with_custom_operations_and_constraints(self) -> None:
        result = validate_task_spec(
            {
                "subject": "math",
                "intent": "goal_search",
                "start": 1,
                "target": 15,
                "max_steps": 10,
                "allowed_operations": ["add", "multiply", "add"],
                "constraints": {"integer_only": False, "allow_negative": True},
            }
        )
        self.assertEqual(result["status"], "ok")
        normalized = result["normalized_task_spec"]
        assert normalized is not None
        self.assertEqual(normalized["allowed_operations"], ["add", "multiply"])
        self.assertEqual(normalized["constraints"], {"integer_only": False, "allow_negative": True})

    def test_task_spec_not_object(self) -> None:
        result = validate_task_spec("not-an-object")
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["errors"][0]["code"], TASK_SPEC_ERROR_CODES["NOT_OBJECT"])

    def test_missing_subject(self) -> None:
        result = validate_task_spec({"intent": "goal_search", "start": 1, "target": 15, "max_steps": 10})
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["errors"][0]["code"], TASK_SPEC_ERROR_CODES["MISSING_FIELD"])
        self.assertEqual(result["errors"][0]["field"], "subject")

    def test_missing_intent(self) -> None:
        result = validate_task_spec({"subject": "math", "start": 1, "target": 15, "max_steps": 10})
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["errors"][0]["code"], TASK_SPEC_ERROR_CODES["MISSING_FIELD"])
        self.assertEqual(result["errors"][0]["field"], "intent")

    def test_unknown_subject(self) -> None:
        result = validate_task_spec(
            {"subject": "physics", "intent": "goal_search", "start": 1, "target": 15, "max_steps": 10}
        )
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["errors"][0]["code"], TASK_SPEC_ERROR_CODES["UNKNOWN_SUBJECT"])

    def test_unknown_intent(self) -> None:
        result = validate_task_spec({"subject": "math", "intent": "solve", "start": 1, "target": 15, "max_steps": 10})
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["errors"][0]["code"], TASK_SPEC_ERROR_CODES["UNKNOWN_INTENT"])

    def test_missing_start(self) -> None:
        result = validate_task_spec({"subject": "math", "intent": "goal_search", "target": 15, "max_steps": 10})
        self.assertEqual(result["status"], "error")
        self.assertTrue(any(err["field"] == "start" for err in result["errors"]))

    def test_missing_target(self) -> None:
        result = validate_task_spec({"subject": "math", "intent": "goal_search", "start": 1, "max_steps": 10})
        self.assertEqual(result["status"], "error")
        self.assertTrue(any(err["field"] == "target" for err in result["errors"]))

    def test_missing_max_steps(self) -> None:
        result = validate_task_spec({"subject": "math", "intent": "goal_search", "start": 1, "target": 15})
        self.assertEqual(result["status"], "error")
        self.assertTrue(any(err["field"] == "max_steps" for err in result["errors"]))

    def test_max_steps_too_small(self) -> None:
        result = validate_task_spec(
            {"subject": "math", "intent": "goal_search", "start": 1, "target": 15, "max_steps": 0}
        )
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["errors"][0]["code"], TASK_SPEC_ERROR_CODES["INVALID_LIMIT"])

    def test_max_steps_too_large(self) -> None:
        result = validate_task_spec(
            {"subject": "math", "intent": "goal_search", "start": 1, "target": 15, "max_steps": 10_000}
        )
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["errors"][0]["code"], TASK_SPEC_ERROR_CODES["INVALID_LIMIT"])

    def test_invalid_operation(self) -> None:
        result = validate_task_spec(
            {
                "subject": "math",
                "intent": "goal_search",
                "start": 1,
                "target": 15,
                "max_steps": 10,
                "allowed_operations": ["python_eval"],
            }
        )
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["errors"][0]["code"], TASK_SPEC_ERROR_CODES["INVALID_OPERATION"])

    def test_non_numeric_start(self) -> None:
        result = validate_task_spec(
            {"subject": "math", "intent": "goal_search", "start": "one", "target": 15, "max_steps": 10}
        )
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["errors"][0]["code"], TASK_SPEC_ERROR_CODES["INVALID_NUMBER"])

    def test_non_numeric_target(self) -> None:
        result = validate_task_spec(
            {"subject": "math", "intent": "goal_search", "start": 1, "target": "fifteen", "max_steps": 10}
        )
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["errors"][0]["code"], TASK_SPEC_ERROR_CODES["INVALID_NUMBER"])

    def test_negative_start_not_allowed_when_allow_negative_false(self) -> None:
        result = validate_task_spec(
            {
                "subject": "math",
                "intent": "goal_search",
                "start": -1,
                "target": 15,
                "max_steps": 10,
                "constraints": {"integer_only": True, "allow_negative": False},
            }
        )
        self.assertEqual(result["status"], "error")
        self.assertTrue(
            any(err["code"] == TASK_SPEC_ERROR_CODES["INVALID_CONSTRAINT"] and err["field"] == "start" for err in result["errors"])
        )

    def test_negative_target_not_allowed_when_allow_negative_false(self) -> None:
        result = validate_task_spec(
            {
                "subject": "math",
                "intent": "goal_search",
                "start": 1,
                "target": -15,
                "max_steps": 10,
                "constraints": {"integer_only": True, "allow_negative": False},
            }
        )
        self.assertEqual(result["status"], "error")
        self.assertTrue(
            any(err["code"] == TASK_SPEC_ERROR_CODES["INVALID_CONSTRAINT"] and err["field"] == "target" for err in result["errors"])
        )

    def test_trace_block_helper(self) -> None:
        validation = validate_task_spec(
            {"subject": "math", "intent": "goal_search", "start": 1, "target": 15, "max_steps": 10}
        )
        block = build_task_spec_validation_trace(validation)
        self.assertEqual(block["task_spec_validation"]["status"], "ok")
        self.assertEqual(block["task_spec_validation"]["errors"], [])

    def test_existing_math_pipeline_still_works(self) -> None:
        result = process_query("Was ist 17 mal 38?")
        self.assertEqual(result["trace"]["status"], "success")
        self.assertEqual(result["trace"]["result"], 646)

    def test_existing_safe_shutdown_still_works(self) -> None:
        result = process_query("Erzaehl mir was ueber Sterne.")
        self.assertEqual(result["trace"]["status"], "safe_shutdown")


if __name__ == "__main__":
    unittest.main()
