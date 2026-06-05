import unittest

from bruce.core import process_query
from bruce.language_adapter import (
    LANGUAGE_ADAPTER_ERROR_CODES,
    build_language_adapter_trace,
    parse_to_task_spec,
)


class TestLanguageAdapter(unittest.TestCase):
    def test_match_rechne_mir_so_lange(self) -> None:
        result = parse_to_task_spec("rechne mir so lange bis ich 15 bei 1 habe")
        self._assert_goal_search_match(result)

    def test_match_rechne_von_bis(self) -> None:
        result = parse_to_task_spec("rechne von 1 bis 15")
        self._assert_goal_search_match(result)

    def test_match_finde_rechenweg(self) -> None:
        result = parse_to_task_spec("finde einen rechenweg von 1 zu 15")
        self._assert_goal_search_match(result)

    def test_match_wie_komme_ich(self) -> None:
        result = parse_to_task_spec("wie komme ich rechnerisch von 1 auf 15")
        self._assert_goal_search_match(result)

    def test_match_starte_bei(self) -> None:
        result = parse_to_task_spec("starte bei 1 und erreiche 15")
        self._assert_goal_search_match(result)

    def test_match_von_auf_rechnen(self) -> None:
        result = parse_to_task_spec("von 1 auf 15 rechnen")
        self._assert_goal_search_match(result)

    def test_no_match_empty(self) -> None:
        result = parse_to_task_spec("")
        self.assertEqual(result["status"], "no_match")
        self.assertEqual(result["errors"][0]["code"], LANGUAGE_ADAPTER_ERROR_CODES["NO_MATCH"])

    def test_no_match_only_numbers(self) -> None:
        result = parse_to_task_spec("1 15")
        self.assertEqual(result["status"], "no_match")
        self.assertEqual(result["errors"][0]["code"], LANGUAGE_ADAPTER_ERROR_CODES["NO_MATCH"])

    def test_no_match_unknown_task(self) -> None:
        result = parse_to_task_spec("erklaere mir gravitation")
        self.assertEqual(result["status"], "no_match")
        self.assertEqual(result["errors"][0]["code"], LANGUAGE_ADAPTER_ERROR_CODES["NO_MATCH"])

    def test_error_ambiguous_input(self) -> None:
        result = parse_to_task_spec("rechne von 1 bis 15 und 20")
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["errors"][0]["code"], LANGUAGE_ADAPTER_ERROR_CODES["AMBIGUOUS_INPUT"])

    def test_error_unsupported_language(self) -> None:
        result = parse_to_task_spec("calculate from 1 to 15")
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["errors"][0]["code"], LANGUAGE_ADAPTER_ERROR_CODES["UNSUPPORTED_LANGUAGE"])

    def test_negative_start_input_not_matched_or_invalid(self) -> None:
        result = parse_to_task_spec("rechne von -1 bis 15")
        self.assertIn(result["status"], ("error", "no_match"))
        if result["status"] == "error":
            self.assertEqual(result["errors"][0]["code"], LANGUAGE_ADAPTER_ERROR_CODES["TASK_SPEC_INVALID"])

    def test_trace_helper(self) -> None:
        result = parse_to_task_spec("rechne von 1 bis 15")
        trace_block = build_language_adapter_trace(result)
        self.assertEqual(trace_block["language_adapter"]["status"], "matched")
        self.assertEqual(trace_block["task_spec"]["intent"], "goal_search")
        self.assertEqual(trace_block["task_spec_validation"]["status"], "ok")

    def test_import_api(self) -> None:
        from bruce.language_adapter import parse_to_task_spec as imported

        result = imported("rechne von 1 bis 15")
        self.assertEqual(result["status"], "matched")

    def test_existing_math_pipeline_still_works(self) -> None:
        result = process_query("Was ist 17 mal 38?")
        self.assertEqual(result["trace"]["status"], "success")
        self.assertEqual(result["trace"]["result"], 646)

    def test_existing_safe_shutdown_still_works(self) -> None:
        result = process_query("Erzaehl mir was ueber Sterne.")
        self.assertEqual(result["trace"]["status"], "safe_shutdown")

    def _assert_goal_search_match(self, result: dict) -> None:
        self.assertEqual(result["status"], "matched")
        self.assertEqual(result["language"], "de")
        self.assertTrue(str(result["pattern_id"]).startswith("DE.MATH.GOAL_SEARCH."))
        candidate = result["task_spec_candidate"]
        self.assertIsNotNone(candidate)
        assert candidate is not None
        self.assertEqual(candidate["subject"], "math")
        self.assertEqual(candidate["intent"], "goal_search")
        self.assertEqual(candidate["start"], 1)
        self.assertEqual(candidate["target"], 15)
        self.assertEqual(candidate["max_steps"], 10)
        validation = result["task_spec_validation"]
        self.assertIsNotNone(validation)
        assert validation is not None
        self.assertEqual(validation["status"], "ok")
        self.assertEqual(validation["errors"], [])


if __name__ == "__main__":
    unittest.main()
