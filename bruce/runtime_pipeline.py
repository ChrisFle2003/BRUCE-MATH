from __future__ import annotations

from datetime import datetime
from typing import Any

from .goal_search_solver import solve_goal_search
from .language_adapter import parse_to_task_spec
from .trace_logger import generate_trace_id


def process_goal_search_text(
    text: str,
    solver_options: dict[str, Any] | None = None,
) -> dict[str, Any]:
    if not isinstance(text, str):
        trace = {
            "trace_id": generate_trace_id(),
            "timestamp": datetime.now().astimezone().isoformat(timespec="seconds"),
            "status": "safe_shutdown",
            "input": text,
            "normalized_input": "",
            "pipeline": "goal_search",
            "language_adapter": {},
            "task_spec": None,
            "task_spec_validation": None,
            "goal_search_solver": None,
            "failed_at": "input_validation",
            "safe_shutdown_reason": "RUNTIME_PIPELINE_INVALID_INPUT",
            "error": {
                "code": "RUNTIME_PIPELINE_INVALID_INPUT",
                "message": "Input must be a string.",
            },
            "claim_scope": "no_claim_safe_shutdown",
        }
        return {
            "status": "safe_shutdown",
            "output": "BRUCE konnte diese Eingabe nicht sicher verarbeiten.",
            "trace": trace,
            "language_adapter_result": None,
            "solver_result": None,
        }

    normalized_input = _normalize_input(text)
    trace: dict[str, Any] = {
        "trace_id": generate_trace_id(),
        "timestamp": datetime.now().astimezone().isoformat(timespec="seconds"),
        "status": "processing",
        "input": text,
        "normalized_input": normalized_input,
        "pipeline": "goal_search",
        "language_adapter": {},
        "task_spec": None,
        "task_spec_validation": None,
        "goal_search_solver": None,
        "failed_at": None,
        "safe_shutdown_reason": None,
        "error": None,
        "claim_scope": "goal_search_within_configured_limits",
    }

    adapter_result = parse_to_task_spec(text)
    trace["language_adapter"] = {
        "status": adapter_result.get("status"),
        "language": adapter_result.get("language"),
        "pattern_id": adapter_result.get("pattern_id"),
    }

    if adapter_result.get("status") == "no_match":
        reason = _first_error_code(adapter_result) or "LANGUAGE_ADAPTER_NO_MATCH"
        output = "BRUCE konnte diese Eingabe nicht sicher einer unterstuetzten Aufgabe zuordnen."
        trace["status"] = "safe_shutdown"
        trace["failed_at"] = "language_adapter"
        trace["safe_shutdown_reason"] = reason
        trace["error"] = {"code": reason, "message": reason}
        trace["claim_scope"] = "no_claim_safe_shutdown"
        return {
            "status": "safe_shutdown",
            "output": output,
            "trace": trace,
            "language_adapter_result": adapter_result,
            "solver_result": None,
        }

    if adapter_result.get("status") == "error":
        validation = adapter_result.get("task_spec_validation")
        if isinstance(validation, dict) and validation.get("status") == "error":
            output = "BRUCE hat eine Aufgabe erkannt, aber die TaskSpec ist ungueltig."
            trace["status"] = "safe_shutdown"
            trace["task_spec"] = adapter_result.get("task_spec_candidate")
            trace["task_spec_validation"] = validation
            trace["failed_at"] = "task_spec_validation"
            trace["safe_shutdown_reason"] = "TASK_SPEC_INVALID"
            trace["error"] = {"code": "TASK_SPEC_INVALID", "message": "TaskSpec validation failed."}
            trace["claim_scope"] = "no_claim_safe_shutdown"
            return {
                "status": "safe_shutdown",
                "output": output,
                "trace": trace,
                "language_adapter_result": adapter_result,
                "solver_result": None,
            }

        reason = _first_error_code(adapter_result) or "GOAL_SEARCH_SOLVER_ERROR"
        output = "BRUCE konnte diese Eingabe nicht sicher verarbeiten."
        trace["status"] = "safe_shutdown"
        trace["failed_at"] = "language_adapter"
        trace["safe_shutdown_reason"] = reason
        trace["error"] = {"code": reason, "message": reason}
        trace["claim_scope"] = "no_claim_safe_shutdown"
        return {
            "status": "safe_shutdown",
            "output": output,
            "trace": trace,
            "language_adapter_result": adapter_result,
            "solver_result": None,
        }

    candidate = adapter_result.get("task_spec_candidate")
    trace["task_spec"] = candidate
    trace["task_spec_validation"] = adapter_result.get("task_spec_validation")
    if not isinstance(candidate, dict):
        output = "BRUCE hat eine Aufgabe erkannt, aber die TaskSpec ist ungueltig."
        trace["status"] = "safe_shutdown"
        trace["failed_at"] = "task_spec_validation"
        trace["safe_shutdown_reason"] = "TASK_SPEC_INVALID"
        trace["error"] = {"code": "TASK_SPEC_INVALID", "message": "TaskSpec candidate missing or invalid."}
        trace["claim_scope"] = "no_claim_safe_shutdown"
        return {
            "status": "safe_shutdown",
            "output": output,
            "trace": trace,
            "language_adapter_result": adapter_result,
            "solver_result": None,
        }

    solver_result = solve_goal_search(candidate, solver_options=solver_options)
    trace["goal_search_solver"] = {
        "status": solver_result.get("status"),
        "solution_policy": solver_result.get("solution_policy"),
        "result": solver_result.get("result"),
        "steps_used": solver_result.get("steps_used"),
        "solutions_found": solver_result.get("solutions_found"),
        "complete": solver_result.get("complete"),
        "visited_states": solver_result.get("visited_states"),
        "reason": solver_result.get("reason"),
    }

    solver_status = solver_result.get("status")
    if solver_status == "success":
        output = _render_success_output(solver_result)
        trace["status"] = "success"
        trace["result"] = solver_result.get("result")
        trace["verification"] = {"status": "solver_result_validated"}
        return {
            "status": "success",
            "output": output,
            "trace": trace,
            "language_adapter_result": adapter_result,
            "solver_result": solver_result,
        }

    if solver_status == "not_found":
        output = "BRUCE hat innerhalb der gesetzten Grenzen keinen Rechenweg gefunden."
        trace["status"] = "not_found"
        trace["verification"] = {"status": "search_complete_within_limits"}
        trace["claim_scope"] = "no_solution_within_configured_limits"
        return {
            "status": "not_found",
            "output": output,
            "trace": trace,
            "language_adapter_result": adapter_result,
            "solver_result": solver_result,
        }

    if solver_status == "partial":
        output = _render_partial_output(solver_result)
        trace["status"] = "partial"
        trace["verification"] = {"status": "partial_due_to_limit"}
        trace["claim_scope"] = "partial_results_within_configured_limits_only"
        return {
            "status": "partial",
            "output": output,
            "trace": trace,
            "language_adapter_result": adapter_result,
            "solver_result": solver_result,
        }

    output = "BRUCE hat eine Aufgabe erkannt, aber der Solver konnte sie nicht sicher verarbeiten."
    trace["status"] = "safe_shutdown"
    trace["failed_at"] = "goal_search_solver"
    trace["safe_shutdown_reason"] = "GOAL_SEARCH_SOLVER_ERROR"
    trace["error"] = {"code": "GOAL_SEARCH_SOLVER_ERROR", "message": "Goal-search solver failed."}
    trace["claim_scope"] = "no_claim_safe_shutdown"
    if solver_result.get("reason") == "TASK_SPEC_INVALID":
        trace["safe_shutdown_reason"] = "TASK_SPEC_INVALID"
        trace["failed_at"] = "task_spec_validation"
        trace["error"] = {"code": "TASK_SPEC_INVALID", "message": "TaskSpec validation failed."}
    return {
        "status": "safe_shutdown",
        "output": output,
        "trace": trace,
        "language_adapter_result": adapter_result,
        "solver_result": solver_result,
    }


def _render_success_output(solver_result: dict[str, Any]) -> str:
    policy = str(solver_result.get("solution_policy") or "first")
    solutions_found = int(solver_result.get("solutions_found") or 0)
    if policy in {"all_within_limits", "time_limited"}:
        return f"BRUCE hat {solutions_found} Rechenwege innerhalb der gesetzten Grenzen gefunden."

    steps = solver_result.get("steps")
    if isinstance(steps, list) and steps:
        expression = steps[-1].get("expression")
        if isinstance(expression, str) and expression:
            if policy == "shortest":
                return f"BRUCE hat einen kuerzesten gefundenen Rechenweg innerhalb der gesetzten Grenzen gefunden: {expression}"
            return f"BRUCE hat einen gueltigen Rechenweg gefunden: {expression}"
    result = solver_result.get("result")
    return f"BRUCE hat einen gueltigen Rechenweg gefunden. Ergebnis: {result}"


def _render_partial_output(solver_result: dict[str, Any]) -> str:
    reason = str(solver_result.get("reason") or "LIMIT_REACHED")
    solutions_found = int(solver_result.get("solutions_found") or 0)
    if reason == "SEARCH_TIME_LIMIT_REACHED":
        return (
            f"BRUCE hat {solutions_found} Rechenwege gefunden. "
            "Die Suche wurde wegen Zeitlimit beendet. Das Ergebnis ist unvollstaendig und nur innerhalb der geprueften Grenzen gueltig."
        )
    if reason == "MAX_SOLUTIONS_REACHED":
        return (
            f"BRUCE hat {solutions_found} Rechenwege gefunden. "
            "Die Suche wurde beim gesetzten Loesungslimit beendet. Das Ergebnis ist unvollstaendig."
        )
    if reason == "SEARCH_VISITED_STATE_LIMIT_REACHED":
        return (
            f"BRUCE hat {solutions_found} Rechenwege gefunden. "
            "Die Suche wurde beim gesetzten Zustandslimit beendet. Das Ergebnis ist unvollstaendig."
        )
    return (
        f"BRUCE hat {solutions_found} Rechenwege gefunden. "
        "Die Suche wurde innerhalb eines Limits beendet. Das Ergebnis ist unvollstaendig."
    )


def _normalize_input(text: str) -> str:
    return " ".join(text.strip().lower().split())


def _first_error_code(result: dict[str, Any]) -> str | None:
    errors = result.get("errors")
    if isinstance(errors, list) and errors:
        first = errors[0]
        if isinstance(first, dict):
            code = first.get("code")
            if isinstance(code, str):
                return code
    return None
