import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from bruce.mcp_adapter import (
    bruce_analyze_sequence,
    bruce_capabilities,
    bruce_generate_range,
    bruce_get_trace,
    bruce_health,
    bruce_list_traces,
    bruce_optimize_expression,
    bruce_preview_linear_equation,
    bruce_preview_quadratic_equation,
    bruce_solve_linear_equation,
    bruce_solve_quadratic_equation,
    bruce_solve_rational_expression,
    bruce_solve_raw,
    bruce_solve_structured,
)
from bruce.mcp_server import BruceMCPServer


class TestBruceMCPAdapter(unittest.TestCase):
    def test_health_reports_adapter_available(self) -> None:
        self.assertEqual(
            bruce_health(),
            {
                "status": "ok",
                "bruce_importable": True,
                "mcp_adapter": "available",
            },
        )

    def test_capabilities_are_structured(self) -> None:
        result = bruce_capabilities()
        self.assertEqual(result["status"], "success")
        self.assertIn("multiplication", result["capabilities"])
        self.assertIn("safe_shutdown_on_invalid_input", result["capabilities"])
        self.assertIn("rational_arithmetic", result["capabilities"])
        self.assertEqual(result["rational_arithmetic"]["mode"], "rational_arithmetic")
        self.assertEqual(result["rational_arithmetic"]["cli_flags"], ["--exact", "--rational"])
        self.assertEqual(result["rational_arithmetic"]["claim_scope"], "exact_rational_arithmetic_mvp")
        self.assertEqual(result["rational_arithmetic"]["supported_operators"], ["+", "-", "*", "/", "^"])
        self.assertEqual(result["rational_arithmetic"]["supported_functions"], ["sqrt", "root"])
        self.assertTrue(result["rational_arithmetic"]["exact_decimal_support"])
        self.assertEqual(result["linear_equation_preview"]["mode"], "linear_equation_mvp")
        self.assertEqual(result["linear_equation_preview"]["status"], "preview")
        self.assertEqual(result["linear_equation_preview"]["supports"], "recognition_only")
        self.assertEqual(result["linear_equation_preview"]["variable"], "x")
        self.assertEqual(result["linear_equation_preview"]["solver"], "not_enabled")
        self.assertEqual(result["linear_equation_solver"]["mode"], "linear_equation_solver_mvp")
        self.assertEqual(result["linear_equation_solver"]["status"], "active")
        self.assertEqual(result["linear_equation_solver"]["supports"], "single_variable_linear_equations_only")
        self.assertEqual(result["linear_equation_solver"]["variable"], "x")
        self.assertEqual(result["linear_equation_solver"]["verification"], "substitution_required")
        self.assertEqual(result["linear_equation_solver"]["scope"], "linear_only")
        self.assertIn("quadratic_equations", result["linear_equation_solver"]["unsupported"])
        self.assertIn("equation_systems", result["linear_equation_solver"]["unsupported"])
        self.assertEqual(result["quadratic_equation_preview"]["mode"], "quadratic_equation_preview_mvp")
        self.assertEqual(result["quadratic_equation_preview"]["status"], "preview")
        self.assertEqual(result["quadratic_equation_preview"]["solver"], "separate_quadratic_equation_solver")
        self.assertEqual(result["quadratic_equation_preview"]["claim_scope"], "quadratic_equation_preview_no_solution_claim")
        self.assertEqual(result["quadratic_equation_solver"]["mode"], "quadratic_equation_solver_mvp")
        self.assertEqual(result["quadratic_equation_solver"]["status"], "active")
        self.assertEqual(result["quadratic_equation_solver"]["supports"], "exact_rational_roots_only")
        self.assertEqual(result["quadratic_equation_solver"]["verification"], "substitution_required")

    def test_solve_raw_returns_bruce_trace_and_persists_append_only(self) -> None:
        with TemporaryDirectory() as tmp:
            trace_root = Path(tmp) / "traces"

            result = bruce_solve_raw(
                {
                    "query": "Was ist 17 mal 38?",
                    "decimal_style": "auto",
                    "persist_trace": True,
                },
                trace_root=trace_root,
            )

            self.assertEqual(result["status"], "success")
            self.assertEqual(result["result_text"], "17 mal 38 ergibt 646.")
            self.assertEqual(result["result"], 646)
            self.assertTrue(result["trace_id"].startswith("TRACE-"))
            self.assertEqual(result["trace"]["status"], "success")
            self.assertTrue(Path(result["persisted_trace_path"]).exists())
            self.assertTrue((trace_root / "index.jsonl").exists())

    def test_solve_raw_does_not_persist_when_disabled(self) -> None:
        with TemporaryDirectory() as tmp:
            trace_root = Path(tmp) / "traces"

            result = bruce_solve_raw(
                {
                    "query": "Was ist 1 plus 1?",
                    "persist_trace": False,
                },
                trace_root=trace_root,
            )

            self.assertEqual(result["status"], "success")
            self.assertIsNone(result["persisted_trace_path"])
            self.assertFalse(trace_root.exists())

    def test_solve_structured_uses_normalized_expression_as_primary_input(self) -> None:
        with TemporaryDirectory() as tmp:
            trace_root = Path(tmp) / "traces"

            result = bruce_solve_structured(
                {
                    "original_user_query": "Kannst du mir 17 mal 38 loesen und erklaeren?",
                    "task_type": "arithmetic",
                    "normalized_expression": "17 * 38",
                    "operation_hint": "division",
                    "language": "de",
                    "requested_output": "explanation",
                    "decimal_style": "auto",
                    "persist_trace": True,
                },
                trace_root=trace_root,
            )

            self.assertEqual(result["status"], "success")
            self.assertEqual(result["result"], 646)
            self.assertEqual(result["trace"]["input"], "17 * 38")
            self.assertEqual(result["trace"]["operation"], "multiply")
            self.assertEqual(result["trace"]["mcp_request_context"]["operation_hint"], "division")
            self.assertEqual(result["explanation_payload"]["operation"], "multiply")
            self.assertEqual(result["explanation_payload"]["trace_id"], result["trace_id"])

    def test_solve_structured_safe_shutdown_does_not_invent_result(self) -> None:
        result = bruce_solve_structured(
            {
                "original_user_query": "Teile 17 durch 0.",
                "task_type": "arithmetic",
                "normalized_expression": "17 / 0",
                "operation_hint": "division",
                "language": "de",
                "requested_output": "explanation",
                "decimal_style": "auto",
                "persist_trace": False,
            }
        )

        self.assertEqual(result["status"], "safe_shutdown")
        self.assertIsNone(result["result"])
        self.assertEqual(result["trace"]["error"]["code"], "DIVISION_BY_ZERO")
        self.assertEqual(result["explanation_payload"]["status"], "safe_shutdown")

    def test_solve_structured_validates_strict_shape(self) -> None:
        result = bruce_solve_structured(
            {
                "original_user_query": "Was ist 1 plus 1?",
                "task_type": "arithmetic",
                "normalized_expression": "1 + 1",
                "operation_hint": "addition",
                "language": "de",
                "requested_output": "explanation",
                "decimal_style": "auto",
                "persist_trace": True,
                "extra": "not allowed",
            }
        )

        self.assertEqual(result["status"], "invalid_request")
        self.assertIn("unknown field: extra", result["errors"])
        self.assertEqual(result["trace"]["status"], "safe_shutdown")
        self.assertEqual(result["trace"]["error"]["code"], "MCP_INVALID_REQUEST")
        self.assertEqual(result["trace"]["failed_at"], "payload_validation")
        self.assertIsNone(result["result"])

    def test_analyze_sequence_returns_trace(self) -> None:
        result = bruce_analyze_sequence({"sequence": [5, 10, 15, 20], "next_values": 2})
        self.assertEqual(result["status"], "success")
        self.assertTrue(result["trace_id"].startswith("TRACE-"))
        self.assertEqual(result["trace"]["pipeline"], "sequence_pattern")
        self.assertEqual(result["trace"]["claim_scope"], "within_checked_pattern_classes_only")

    def test_mcp_validation_error_has_safe_shutdown_trace(self) -> None:
        result = bruce_analyze_sequence({"sequence": [5]})
        self.assertEqual(result["status"], "invalid_request")
        self.assertEqual(result["trace"]["status"], "safe_shutdown")
        self.assertEqual(result["trace"]["error"]["code"], "MCP_INVALID_REQUEST")
        self.assertEqual(result["trace"]["safe_shutdown_reason"], "MCP_INVALID_REQUEST")

    def test_generate_range_returns_trace(self) -> None:
        result = bruce_generate_range({"start": 1, "stop": 3, "step": 1})
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["values"], [1, 2, 3])
        self.assertEqual(result["trace"]["pipeline"], "mcp_generate_range")
        self.assertEqual(result["trace"]["result"], [1, 2, 3])

    def test_optimize_expression_returns_trace(self) -> None:
        result = bruce_optimize_expression({"expression": "3 + 3 + 3"})
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["optimized_form"], "3 * 3")
        self.assertEqual(result["trace"]["pipeline"], "mcp_optimize_expression")
        self.assertEqual(result["trace"]["rule_id"], "repeated_addition_to_multiplication")
        self.assertEqual(result["trace"]["rule_version"], "v1")
        self.assertEqual(result["trace"]["component_version"], "v1")

    def test_solve_rational_expression_returns_trace_and_persists(self) -> None:
        with TemporaryDirectory() as tmp:
            trace_root = Path(tmp) / "traces"
            result = bruce_solve_rational_expression(
                {
                    "expression": "0.1 + 0.2",
                    "persist_trace": True,
                },
                trace_root=trace_root,
            )

            self.assertEqual(result["status"], "solved")
            self.assertEqual(result["result"]["text"], "3/10")
            self.assertEqual(result["trace_meta"]["pipeline"], "rational_arithmetic")
            self.assertEqual(result["claim_scope"], "exact_rational_arithmetic_mvp")
            self.assertTrue(Path(result["persisted_trace_path"]).exists())
            self.assertTrue((trace_root / "index.jsonl").exists())

    def test_solve_rational_expression_validation_error_has_trace(self) -> None:
        result = bruce_solve_rational_expression({"expression": "", "persist_trace": False})
        self.assertEqual(result["status"], "invalid_request")
        self.assertIn("expression must be a non-empty string", result["errors"])
        self.assertEqual(result["trace"]["status"], "safe_shutdown")

    def test_solve_rational_expression_supports_power_and_root(self) -> None:
        power_result = bruce_solve_rational_expression({"expression": "2^-3", "persist_trace": False})
        self.assertEqual(power_result["status"], "solved")
        self.assertEqual(power_result["result"]["text"], "1/8")
        self.assertEqual(power_result["trace_meta"]["pipeline"], "rational_arithmetic")

        root_result = bruce_solve_rational_expression({"expression": "root(8,3)", "persist_trace": False})
        self.assertEqual(root_result["status"], "solved")
        self.assertEqual(root_result["result"]["text"], "2")

    def test_solve_rational_expression_rejects_non_exact_root(self) -> None:
        result = bruce_solve_rational_expression({"expression": "sqrt(2)", "persist_trace": False})
        self.assertEqual(result["status"], "unsupported_expression")
        self.assertEqual(result["error"]["code"], "ROOT_NOT_EXACT")
        self.assertEqual(result["claim_scope"], "no_claim_safe_shutdown")

    def test_preview_linear_equation_returns_trace_and_persists(self) -> None:
        with TemporaryDirectory() as tmp:
            trace_root = Path(tmp) / "traces"
            result = bruce_preview_linear_equation(
                {
                    "expression": "2*x + 3 = 7",
                    "persist_trace": True,
                },
                trace_root=trace_root,
            )

            self.assertEqual(result["status"], "recognized")
            self.assertEqual(result["lhs"], "2*x + 3")
            self.assertEqual(result["rhs"], "7")
            self.assertEqual(result["variable"], "x")
            self.assertIsNone(result["result"])
            self.assertEqual(result["claim_scope"], "linear_equation_recognition_mvp")
            self.assertEqual(result["trace_meta"]["pipeline"], "linear_equation_mvp")
            self.assertTrue(Path(result["persisted_trace_path"]).exists())

    def test_preview_linear_equation_rejects_nonlinear_input(self) -> None:
        result = bruce_preview_linear_equation({"expression": "x*x = 4", "persist_trace": False})
        self.assertEqual(result["status"], "unsupported_expression")
        self.assertEqual(result["error"]["code"], "LINEAR_EQUATION_UNSUPPORTED_NONLINEAR_TERM")
        self.assertIsNone(result["persisted_trace_path"])

    def test_preview_linear_equation_validation_error_has_trace(self) -> None:
        result = bruce_preview_linear_equation({"expression": "", "persist_trace": False})
        self.assertEqual(result["status"], "invalid_request")
        self.assertIn("expression must be a non-empty string", result["errors"])
        self.assertEqual(result["trace"]["status"], "safe_shutdown")

    def test_solve_linear_equation_returns_trace_and_persists(self) -> None:
        with TemporaryDirectory() as tmp:
            trace_root = Path(tmp) / "traces"
            result = bruce_solve_linear_equation(
                {
                    "expression": "2*x + 3 = 7",
                    "persist_trace": True,
                },
                trace_root=trace_root,
            )

            self.assertEqual(result["status"], "solved")
            self.assertEqual(result["result"]["value"]["text"], "2")
            self.assertEqual(result["verification"]["status"], "verified_by_substitution")
            self.assertEqual(result["trace_meta"]["pipeline"], "linear_equation_solver_mvp")
            self.assertTrue(Path(result["persisted_trace_path"]).exists())

    def test_solve_linear_equation_handles_parenthesized_implicit_multiplication(self) -> None:
        result = bruce_solve_linear_equation({"expression": "2(x + 3) = 10", "persist_trace": False})
        self.assertEqual(result["status"], "solved")
        self.assertEqual(result["result"]["value"]["text"], "2")
        self.assertEqual(result["verification"]["status"], "verified_by_substitution")
        self.assertEqual(result["claim_scope"], "linear_equation_solver_mvp")
        self.assertEqual(result["lhs"]["prepared_text"], "2*(x+3)")
        self.assertIn("trace_meta", result)
        self.assertIn("proof_steps", result)

    def test_solve_linear_equation_rejects_nonlinear_input(self) -> None:
        result = bruce_solve_linear_equation({"expression": "x^2 = 4", "persist_trace": False})
        self.assertEqual(result["status"], "unsupported_expression")
        self.assertEqual(result["error"]["code"], "LINEAR_EQUATION_UNSUPPORTED_POWER")
        self.assertIsNone(result["persisted_trace_path"])

    def test_solve_linear_equation_rejects_implicit_nonlinear_input(self) -> None:
        result = bruce_solve_linear_equation({"expression": "x(x + 1) = 2", "persist_trace": False})
        self.assertEqual(result["status"], "unsupported_expression")
        self.assertEqual(result["error"]["code"], "LINEAR_EQUATION_UNSUPPORTED_NONLINEAR_MULTIPLICATION")
        self.assertEqual(result["verification"]["status"], "not_reached")
        self.assertEqual(result["claim_scope"], "no_claim_safe_shutdown")
        self.assertIn("trace_meta", result)
        self.assertIsNone(result["persisted_trace_path"])

    def test_solve_linear_equation_validation_error_has_trace(self) -> None:
        result = bruce_solve_linear_equation({"expression": "", "persist_trace": False})
        self.assertEqual(result["status"], "invalid_request")
        self.assertIn("expression must be a non-empty string", result["errors"])
        self.assertEqual(result["trace"]["status"], "safe_shutdown")

    def test_preview_quadratic_equation_returns_trace_and_persists(self) -> None:
        with TemporaryDirectory() as tmp:
            trace_root = Path(tmp) / "traces"
            result = bruce_preview_quadratic_equation(
                {
                    "expression": "2x^2 + 3x + 1 = 0",
                    "persist_trace": True,
                },
                trace_root=trace_root,
            )

            self.assertEqual(result["status"], "recognized")
            self.assertEqual(result["classification"], "quadratic_candidate")
            self.assertEqual(result["degree"], 2)
            self.assertIsNone(result["result"])
            self.assertEqual(result["verification"]["status"], "preview_not_solved")
            self.assertEqual(result["trace_meta"]["pipeline"], "quadratic_equation_preview_mvp")
            self.assertTrue(Path(result["persisted_trace_path"]).exists())

    def test_preview_quadratic_equation_rejects_factored_input(self) -> None:
        result = bruce_preview_quadratic_equation({"expression": "(x + 1)(x - 1) = 0", "persist_trace": False})
        self.assertEqual(result["status"], "unsupported_expression")
        self.assertEqual(result["error"]["code"], "QUADRATIC_EQUATION_UNSUPPORTED_DEGREE")
        self.assertEqual(result["verification"]["status"], "not_reached")
        self.assertEqual(result["claim_scope"], "no_claim_safe_shutdown")
        self.assertIsNone(result["persisted_trace_path"])

    def test_preview_quadratic_equation_validation_error_has_trace(self) -> None:
        result = bruce_preview_quadratic_equation({"expression": "", "persist_trace": False})
        self.assertEqual(result["status"], "invalid_request")
        self.assertIn("expression must be a non-empty string", result["errors"])
        self.assertEqual(result["trace"]["status"], "safe_shutdown")

    def test_solve_quadratic_equation_returns_trace_and_persists(self) -> None:
        with TemporaryDirectory() as tmp:
            trace_root = Path(tmp) / "traces"
            result = bruce_solve_quadratic_equation(
                {
                    "expression": "x^2 - 4 = 0",
                    "persist_trace": True,
                },
                trace_root=trace_root,
            )

            self.assertEqual(result["status"], "solved")
            self.assertEqual(result["result"]["solution_set"], "two_real_roots")
            self.assertEqual([value["text"] for value in result["result"]["values"]], ["-2", "2"])
            self.assertEqual(result["verification"]["status"], "verified_by_substitution")
            self.assertEqual(result["trace_meta"]["pipeline"], "quadratic_equation_solver_mvp")
            self.assertIn("proof_steps", result)
            self.assertEqual(result["proof_steps"][-1]["step"], "emit_solution_claim")
            self.assertTrue(Path(result["persisted_trace_path"]).exists())

    def test_solve_quadratic_equation_irrational_roots_not_claimed(self) -> None:
        result = bruce_solve_quadratic_equation({"expression": "x^2 - 2 = 0", "persist_trace": False})
        self.assertEqual(result["status"], "unsupported_solution_type")
        self.assertIsNone(result["result"])
        self.assertEqual(result["claim_scope"], "no_claim_safe_shutdown")
        self.assertEqual(result["verification"]["status"], "not_reached")
        self.assertIsNone(result["persisted_trace_path"])

    def test_solve_quadratic_equation_validation_error_has_trace(self) -> None:
        result = bruce_solve_quadratic_equation({"expression": "", "persist_trace": False})
        self.assertEqual(result["status"], "invalid_request")
        self.assertIn("expression must be a non-empty string", result["errors"])
        self.assertEqual(result["trace"]["status"], "safe_shutdown")

    def test_get_trace_roundtrip_stays_inside_trace_root(self) -> None:
        with TemporaryDirectory() as tmp:
            trace_root = Path(tmp) / "traces"
            solved = bruce_solve_raw(
                {
                    "query": "Was ist 6 mal 7?",
                    "persist_trace": True,
                },
                trace_root=trace_root,
            )

            found = bruce_get_trace({"trace_id": solved["trace_id"]}, trace_root=trace_root)
            self.assertTrue(found["found"])
            self.assertEqual(found["trace"]["trace_id"], solved["trace_id"])

            outside_trace = Path(tmp) / "outside.json"
            outside_trace.write_text(json.dumps(solved["trace"], ensure_ascii=False), encoding="utf-8")
            (trace_root / "index.jsonl").write_text(
                json.dumps(
                    {
                        "trace_id": solved["trace_id"],
                        "timestamp": solved["trace"]["timestamp"],
                        "status": "success",
                        "module_id": "MATH.ARITH.MULTIPLICATION.001",
                        "path": str(outside_trace),
                    },
                    ensure_ascii=False,
                )
                + "\n",
                encoding="utf-8",
            )

            blocked = bruce_get_trace({"trace_id": solved["trace_id"]}, trace_root=trace_root)
            self.assertTrue(blocked["found"])
            self.assertNotEqual(blocked["trace"].get("path"), str(outside_trace))

    def test_get_trace_rejects_index_path_outside_trace_root(self) -> None:
        with TemporaryDirectory() as tmp:
            trace_root = Path(tmp) / "traces"
            trace_root.mkdir()
            outside_trace = Path(tmp) / "outside.json"
            trace_id = "TRACE-20260602000000000000-deadbe"
            outside_trace.write_text(
                json.dumps({"trace_id": trace_id, "status": "success", "result": 999}, ensure_ascii=False),
                encoding="utf-8",
            )
            (trace_root / "index.jsonl").write_text(
                json.dumps(
                    {
                        "trace_id": trace_id,
                        "timestamp": "2026-06-02T00:00:00+00:00",
                        "status": "success",
                        "module_id": "MATH.ARITH.ADDITION.001",
                        "path": str(outside_trace),
                    },
                    ensure_ascii=False,
                )
                + "\n",
                encoding="utf-8",
            )

            result = bruce_get_trace({"trace_id": trace_id}, trace_root=trace_root)

            self.assertFalse(result["found"])
            self.assertIsNone(result["trace"])

    def test_list_traces_validates_limit_and_filters_status(self) -> None:
        with TemporaryDirectory() as tmp:
            trace_root = Path(tmp) / "traces"
            bruce_solve_raw({"query": "Was ist 2 plus 2?", "persist_trace": True}, trace_root=trace_root)
            bruce_solve_raw({"query": "Was ist 2 geteilt durch 0?", "persist_trace": True}, trace_root=trace_root)

            listed = bruce_list_traces({"status": "success", "limit": 10}, trace_root=trace_root)
            self.assertEqual(listed["status"], "success")
            self.assertTrue(listed["records"])
            self.assertTrue(all(record["status"] == "success" for record in listed["records"]))

            invalid = bruce_list_traces({"limit": 101}, trace_root=trace_root)
            self.assertEqual(invalid["status"], "invalid_request")
            self.assertIn("limit must be between 1 and 100", invalid["errors"])


class TestBruceMCPServer(unittest.TestCase):
    def test_server_handle_lists_tools(self) -> None:
        with TemporaryDirectory() as tmp:
            server = BruceMCPServer(trace_root=Path(tmp) / "traces")
            response = server.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})

            self.assertIsNotNone(response)
            assert response is not None
            tool_names = [tool["name"] for tool in response["result"]["tools"]]
            self.assertIn("bruce_solve_raw", tool_names)
            self.assertIn("bruce_solve_structured", tool_names)
            self.assertIn("bruce_solve_rational_expression", tool_names)
            self.assertIn("bruce_preview_linear_equation", tool_names)
            self.assertIn("bruce_solve_linear_equation", tool_names)
            self.assertIn("bruce_preview_quadratic_equation", tool_names)
            self.assertIn("bruce_solve_quadratic_equation", tool_names)

    def test_stdio_server_solves_raw_math_task(self) -> None:
        with TemporaryDirectory() as tmp:
            trace_root = Path(tmp) / "traces"
            process = subprocess.Popen(
                [
                    sys.executable,
                    "-m",
                    "bruce.mcp_server",
                    "--trace-root",
                    str(trace_root),
                ],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            assert process.stdin is not None
            assert process.stdout is not None
            try:
                initialized = _send_mcp_message(process, 1, "initialize", {})
                self.assertEqual(initialized["result"]["serverInfo"]["name"], "bruce-core-mcp")

                listed = _send_mcp_message(process, 2, "tools/list", {})
                self.assertTrue(any(tool["name"] == "bruce_solve_raw" for tool in listed["result"]["tools"]))

                solved = _send_mcp_message(
                    process,
                    3,
                    "tools/call",
                    {
                        "name": "bruce_solve_raw",
                        "arguments": {
                            "query": "What is (2 + 3) * 4?",
                            "decimal_style": "auto",
                            "persist_trace": True,
                        },
                    },
                )
                payload = json.loads(solved["result"]["content"][0]["text"])

                self.assertEqual(payload["status"], "success")
                self.assertEqual(payload["result"], 20)
                self.assertEqual(payload["trace"]["operation"], "expression_eval")
                self.assertTrue((trace_root / "index.jsonl").exists())
            finally:
                process.terminate()
                process.wait(timeout=5)
                if process.stdin is not None:
                    process.stdin.close()
                if process.stdout is not None:
                    process.stdout.close()
                if process.stderr is not None:
                    process.stderr.close()


def _send_mcp_message(
    process: subprocess.Popen[bytes],
    message_id: int,
    method: str,
    params: dict[str, object],
) -> dict[str, object]:
    assert process.stdin is not None
    assert process.stdout is not None
    message = {"jsonrpc": "2.0", "id": message_id, "method": method, "params": params}
    body = json.dumps(message, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    process.stdin.write(f"Content-Length: {len(body)}\r\n\r\n".encode("ascii"))
    process.stdin.write(body)
    process.stdin.flush()
    return _read_mcp_message(process.stdout)


def _read_mcp_message(stream: object) -> dict[str, object]:
    headers: dict[str, str] = {}
    while True:
        line = stream.readline()
        if not line:
            raise AssertionError("MCP server closed stdout before response")
        line_text = line.decode("ascii").strip()
        if not line_text:
            break
        key, _, value = line_text.partition(":")
        headers[key.lower()] = value.strip()
    content_length = int(headers["content-length"])
    payload = stream.read(content_length)
    data = json.loads(payload.decode("utf-8"))
    assert isinstance(data, dict)
    return data


if __name__ == "__main__":
    unittest.main()
