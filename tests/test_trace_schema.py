import unittest

from bruce.trace_schema import safe_shutdown_trace, successful_trace


class TestTraceSchema(unittest.TestCase):
    def test_successful_trace_contains_required_claim_fields(self) -> None:
        trace = successful_trace(
            pipeline="unit_test",
            mode="success_path",
            user_input="1+1",
            normalized_input="1 + 1",
            result=2,
            output="2",
            verification_status="verified",
            claim_scope="unit_test_scope",
            steps=[{"step": "evaluate", "status": "ok"}],
            extra={"component_versions": [{"component_id": "unit_test", "version": "1"}]},
        )

        for field in [
            "trace_id",
            "timestamp",
            "trace_schema_version",
            "pipeline",
            "mode",
            "status",
            "input",
            "normalized_input",
            "claim_scope",
            "verification",
            "steps",
        ]:
            self.assertIn(field, trace)

        self.assertEqual(trace["status"], "success")
        self.assertEqual(trace["verification"]["status"], "verified")
        self.assertEqual(trace["claim_scope"], "unit_test_scope")

    def test_safe_shutdown_trace_contains_required_error_fields(self) -> None:
        trace = safe_shutdown_trace(
            pipeline="unit_test",
            mode="failure_path",
            user_input="bad",
            normalized_input="bad",
            failed_at="input_validation",
            reason="INVALID_INPUT",
            message="Invalid input.",
            steps=[{"step": "validate", "status": "error"}],
        )

        self.assertEqual(trace["status"], "safe_shutdown")
        self.assertEqual(trace["failed_at"], "input_validation")
        self.assertEqual(trace["safe_shutdown_reason"], "INVALID_INPUT")
        self.assertEqual(trace["error"]["code"], "INVALID_INPUT")
        self.assertEqual(trace["error"]["message"], "Invalid input.")
        self.assertIsNone(trace["result"])
        self.assertEqual(trace["verification"]["status"], "not_reached")
        self.assertEqual(trace["claim_scope"], "no_claim_safe_shutdown")


if __name__ == "__main__":
    unittest.main()
