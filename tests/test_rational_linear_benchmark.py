from __future__ import annotations

import json
import time
import unittest
from typing import Any

from bruce.linear_equation import solve_linear_equation
from bruce.rational_arithmetic import evaluate_rational_expression


BENCHMARK_CASES = [
    {"case_id": "R001", "kind": "rational", "input": "1/2 + 1/3", "expected": "5/6", "expect": "solved"},
    {"case_id": "R002", "kind": "rational", "input": "2^3", "expected": "8", "expect": "solved"},
    {"case_id": "R003", "kind": "rational", "input": "(1/2)^2", "expected": "1/4", "expect": "solved"},
    {"case_id": "R004", "kind": "rational", "input": "2^-3", "expected": "1/8", "expect": "solved"},
    {"case_id": "R005", "kind": "rational", "input": "sqrt(4)", "expected": "2", "expect": "solved"},
    {"case_id": "R006", "kind": "rational", "input": "sqrt(4/9)", "expected": "2/3", "expect": "solved"},
    {"case_id": "R007", "kind": "rational", "input": "root(8,3)", "expected": "2", "expect": "solved"},
    {"case_id": "R008", "kind": "rational", "input": "sqrt(2)", "expected": "ROOT_NOT_EXACT", "expect": "safe_shutdown"},
    {"case_id": "R009", "kind": "rational", "input": "sqrt(-1)", "expected": "ROOT_NEGATIVE_UNSUPPORTED", "expect": "safe_shutdown"},
    {"case_id": "R010", "kind": "rational", "input": "2^1000", "expected": "POWER_RESULT_TOO_LARGE", "expect": "safe_shutdown"},
    {"case_id": "R011", "kind": "rational", "input": "0^-1", "expected": "DIVISION_BY_ZERO", "expect": "safe_shutdown"},
    {"case_id": "L001", "kind": "linear", "input": "2*x + 3 = 7", "expected": "x = 2", "expect": "solved"},
    {"case_id": "L002", "kind": "linear", "input": "x + 1 = x + 2", "expected": "no_solution", "expect": "no_solution"},
    {"case_id": "L003", "kind": "linear", "input": "x + 1 = x + 1", "expected": "infinite_solutions", "expect": "infinite_solutions"},
    {"case_id": "L004", "kind": "linear", "input": "x^2 + 1 = 0", "expected": "LINEAR_EQUATION_UNSUPPORTED_POWER", "expect": "safe_shutdown"},
    {"case_id": "L005", "kind": "linear", "input": "sqrt(x) = 2", "expected": "LINEAR_EQUATION_UNSUPPORTED_FUNCTION", "expect": "safe_shutdown"},
    {"case_id": "L006", "kind": "linear", "input": "2^x = 8", "expected": "LINEAR_EQUATION_UNSUPPORTED_POWER", "expect": "safe_shutdown"},
    {"case_id": "L007", "kind": "linear", "input": "1/(x+1) = 2", "expected": "LINEAR_EQUATION_UNSUPPORTED_DIVISION_BY_VARIABLE", "expect": "safe_shutdown"},
    {"case_id": "L008", "kind": "linear", "input": "y + 1 = 2", "expected": "LINEAR_EQUATION_UNSUPPORTED_VARIABLE", "expect": "safe_shutdown"},
]


def _run_case(case: dict[str, str]) -> dict[str, Any]:
    started = time.perf_counter()
    if case["kind"] == "rational":
        result = evaluate_rational_expression(case["input"])
    else:
        result = solve_linear_equation(case["input"])
    runtime = time.perf_counter() - started

    trace_meta = result.get("trace_meta") if isinstance(result.get("trace_meta"), dict) else {}
    trace_id = trace_meta.get("trace_id")

    actual: Any
    if isinstance(result.get("result"), dict) and result["result"].get("kind"):
        actual = result["result"]["kind"]
    elif isinstance(result.get("result"), dict) and result["result"].get("text"):
        actual = result["result"]["text"]
    elif isinstance(result.get("error"), dict):
        actual = result["error"].get("code")
    else:
        actual = result.get("status")

    status: str
    failure_reason: str | None = None

    if case["expect"] == "solved":
        if result.get("status") == "solved" and actual == case["expected"]:
            status = "PASS"
        elif result.get("status") in {"unsupported_expression", "invalid_input"}:
            status = "FAIL_WRONG"
            failure_reason = "safe_shutdown_instead_of_expected_solution"
        else:
            status = "FAIL_WRONG"
            failure_reason = "wrong_solution"
    elif case["expect"] in {"no_solution", "infinite_solutions"}:
        if result.get("status") == case["expect"] and actual == case["expected"]:
            status = "PASS"
        else:
            status = "FAIL_WRONG"
            failure_reason = "solution_set_classification_mismatch"
    else:
        if result.get("status") in {"unsupported_expression", "invalid_input"} and actual == case["expected"]:
            status = "UNSUPPORTED_OK"
        elif result.get("status") == "solved":
            status = "FAIL_WRONG"
            failure_reason = "unsafe_confident_claim"
        else:
            status = "FAIL_WRONG"
            failure_reason = "unexpected_safe_shutdown_reason"

    if not trace_id:
        status = "FAIL_TRACE"
        failure_reason = "missing_trace_id"

    return {
        "case_id": case["case_id"],
        "input": case["input"],
        "expected": case["expected"],
        "actual": actual,
        "status": status,
        "trace_id": trace_id,
        "runtime": round(runtime, 9),
        "failure_reason": failure_reason,
        "result_status": result.get("status"),
    }


class TestRationalLinearBenchmark(unittest.TestCase):
    def test_rational_linear_benchmark(self) -> None:
        records = [_run_case(case) for case in BENCHMARK_CASES]
        failures = [record for record in records if record["status"].startswith("FAIL")]

        summary = {
            "total": len(records),
            "pass": sum(1 for record in records if record["status"] == "PASS"),
            "unsupported_ok": sum(1 for record in records if record["status"] == "UNSUPPORTED_OK"),
            "fail": len(failures),
            "records": records,
        }

        self.assertFalse(failures, json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    unittest.main()
