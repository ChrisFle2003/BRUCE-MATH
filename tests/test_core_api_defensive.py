import unittest

from bruce.core import BruceCore


class TestCoreAPIDefensive(unittest.TestCase):
    def test_process_none_returns_safe_shutdown_trace(self) -> None:
        result = BruceCore().process(None)  # type: ignore[arg-type]

        self.assertEqual(result.trace["status"], "safe_shutdown")
        self.assertEqual(result.trace["failed_at"], "input_validation")
        self.assertEqual(result.trace["safe_shutdown_reason"], "INVALID_INPUT")
        self.assertEqual(result.trace["error"]["code"], "INVALID_INPUT")
        self.assertIsNone(result.trace["result"])

    def test_process_non_string_inputs_return_safe_shutdown(self) -> None:
        core = BruceCore()
        for payload in [123, ["x"], {"query": "1+1"}]:
            with self.subTest(payload=payload):
                result = core.process(payload)  # type: ignore[arg-type]
                self.assertEqual(result.trace["status"], "safe_shutdown")
                self.assertEqual(result.trace["failed_at"], "input_validation")
                self.assertEqual(result.trace["error"]["code"], "INVALID_INPUT")
                self.assertEqual(result.trace["claim_scope"], "no_claim_safe_shutdown")


if __name__ == "__main__":
    unittest.main()
