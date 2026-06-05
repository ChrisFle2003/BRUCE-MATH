from __future__ import annotations

from typing import Any

from .goal_search_solver import solve_goal_search
from .language_adapter import parse_to_task_spec
from .trace_schema import mode_trace, safe_shutdown_trace, verification_trace

_GOAL_SEARCH_PIPELINE = "goal_search"
_GOAL_SEARCH_MODE = "goal_search"
_ALLOWED_SOLVER_OPTION_KEYS = {
    "solution_policy",
    "max_solutions",
    "max_steps",
    "max_visited_states",
    "time_limit_seconds",
}


def process_goal_search_text(
    text: str,
    solver_options: dict[str, Any] | None = None,
) -> dict[str, Any]:
    if not isinstance(text, str):
        trace = safe_shutdown_trace(
            pipeline=_GOAL_SEARCH_PIPELINE,
            mode=_GOAL_SEARCH_MODE,
            user_input=text,
            normalized_input="",
            failed_at="input_validation",
            reason="RUNTIME_PIPELINE_INVALID_INPUT",
            message="Input must be a string.",
            extra={
                "language_adapter": {},
                "task_spec": None,
                "task_spec_validation": None,
                "goal_search_solver": None,
            },
        )
        return {
            "status": "safe_shutdown",
            "output": "BRUCE konnte diese Eingabe nicht sicher verarbeiten.",
            "trace": trace,
            "language_adapter_result": None,
            "solver_result": None,
        }

    normalized_input = _normalize_input(text)
    normalized_solver_options, option_error = _normalize_solver_options_input(solver_options)
    if option_error is not None:
        trace = safe_shutdown_trace(
            pipeline=_GOAL_SEARCH_PIPELINE,
            mode=_GOAL_SEARCH_MODE,
            user_input=text,
            normalized_input=normalized_input,
            failed_at="solver_options_validation",
            reason=option_error,
            message="solver_options must be an object if provided.",
            extra={
                "language_adapter": {},
                "task_spec": None,
                "task_spec_validation": None,
                "goal_search_solver": None,
            },
        )
        return {
            "status": "safe_shutdown",
            "output": "BRUCE konnte diese Eingabe nicht sicher verarbeiten.",
            "trace": trace,
            "language_adapter_result": None,
            "solver_result": None,
        }

    adapter_result = parse_to_task_spec(text)
    language_adapter_trace = {
        "status": adapter_result.get("status"),
        "language": adapter_result.get("language"),
        "pattern_id": adapter_result.get("pattern_id"),
    }

    if adapter_result.get("status") == "no_match":
        reason = _first_error_code(adapter_result) or "LANGUAGE_ADAPTER_NO_MATCH"
        output = "BRUCE konnte diese Eingabe nicht sicher einer unterstuetzten Aufgabe zuordnen."
        trace = safe_shutdown_trace(
            pipeline=_GOAL_SEARCH_PIPELINE,
            mode=_GOAL_SEARCH_MODE,
            user_input=text,
            normalized_input=normalized_input,
            failed_at="language_adapter",
            reason=reason,
            message=reason,
            output=output,
            extra={
                "language_adapter": language_adapter_trace,
                "task_spec": None,
                "task_spec_validation": None,
                "goal_search_solver": None,
            },
        )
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
            trace = safe_shutdown_trace(
                pipeline=_GOAL_SEARCH_PIPELINE,
                mode=_GOAL_SEARCH_MODE,
                user_input=text,
                normalized_input=normalized_input,
                failed_at="task_spec_validation",
                reason="TASK_SPEC_INVALID",
                message="TaskSpec validation failed.",
                output=output,
                extra={
                    "language_adapter": language_adapter_trace,
                    "task_spec": adapter_result.get("task_spec_candidate"),
                    "task_spec_validation": validation,
                    "goal_search_solver": None,
                },
            )
            return {
                "status": "safe_shutdown",
                "output": output,
                "trace": trace,
                "language_adapter_result": adapter_result,
                "solver_result": None,
            }

        reason = _first_error_code(adapter_result) or "GOAL_SEARCH_SOLVER_ERROR"
        output = "BRUCE konnte diese Eingabe nicht sicher verarbeiten."
        trace = safe_shutdown_trace(
            pipeline=_GOAL_SEARCH_PIPELINE,
            mode=_GOAL_SEARCH_MODE,
            user_input=text,
            normalized_input=normalized_input,
            failed_at="language_adapter",
            reason=reason,
            message=reason,
            output=output,
            extra={
                "language_adapter": language_adapter_trace,
                "task_spec": None,
                "task_spec_validation": adapter_result.get("task_spec_validation"),
                "goal_search_solver": None,
            },
        )
        return {
            "status": "safe_shutdown",
            "output": output,
            "trace": trace,
            "language_adapter_result": adapter_result,
            "solver_result": None,
        }

    candidate = adapter_result.get("task_spec_candidate")
    task_spec_validation = adapter_result.get("task_spec_validation")
    if not isinstance(candidate, dict):
        output = "BRUCE hat eine Aufgabe erkannt, aber die TaskSpec ist ungueltig."
        trace = safe_shutdown_trace(
            pipeline=_GOAL_SEARCH_PIPELINE,
            mode=_GOAL_SEARCH_MODE,
            user_input=text,
            normalized_input=normalized_input,
            failed_at="task_spec_validation",
            reason="TASK_SPEC_INVALID",
            message="TaskSpec candidate missing or invalid.",
            output=output,
            extra={
                "language_adapter": language_adapter_trace,
                "task_spec": candidate,
                "task_spec_validation": task_spec_validation,
                "goal_search_solver": None,
            },
        )
        return {
            "status": "safe_shutdown",
            "output": output,
            "trace": trace,
            "language_adapter_result": adapter_result,
            "solver_result": None,
        }

    solver_result = solve_goal_search(candidate, solver_options=normalized_solver_options)
    goal_search_solver_trace = {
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
    trace_extra = {
        "language_adapter": language_adapter_trace,
        "task_spec": candidate,
        "task_spec_validation": task_spec_validation,
        "goal_search_solver": goal_search_solver_trace,
    }

    if solver_status == "success":
        output = _render_success_output(solver_result)
        trace = mode_trace(
            pipeline=_GOAL_SEARCH_PIPELINE,
            mode=_GOAL_SEARCH_MODE,
            status="success",
            user_input=text,
            normalized_input=normalized_input,
            output=output,
            result=solver_result.get("result"),
            verification=verification_trace("solver_result_validated"),
            claim_scope="goal_search_within_configured_limits",
            extra=trace_extra,
        )
        return {
            "status": "success",
            "output": output,
            "trace": trace,
            "language_adapter_result": adapter_result,
            "solver_result": solver_result,
        }

    if solver_status == "not_found":
        output = "BRUCE hat innerhalb der gesetzten Grenzen keinen Rechenweg gefunden."
        trace = mode_trace(
            pipeline=_GOAL_SEARCH_PIPELINE,
            mode=_GOAL_SEARCH_MODE,
            status="not_found",
            user_input=text,
            normalized_input=normalized_input,
            output=output,
            result=None,
            verification=verification_trace("search_complete_within_limits"),
            claim_scope="no_solution_within_configured_limits",
            extra=trace_extra,
        )
        return {
            "status": "not_found",
            "output": output,
            "trace": trace,
            "language_adapter_result": adapter_result,
            "solver_result": solver_result,
        }

    if solver_status == "partial":
        output = _render_partial_output(solver_result)
        trace = mode_trace(
            pipeline=_GOAL_SEARCH_PIPELINE,
            mode=_GOAL_SEARCH_MODE,
            status="partial",
            user_input=text,
            normalized_input=normalized_input,
            output=output,
            result=solver_result.get("result"),
            verification=verification_trace("partial_due_to_limit"),
            claim_scope="partial_results_within_configured_limits_only",
            extra=trace_extra,
        )
        return {
            "status": "partial",
            "output": output,
            "trace": trace,
            "language_adapter_result": adapter_result,
            "solver_result": solver_result,
        }

    output = "BRUCE hat eine Aufgabe erkannt, aber der Solver konnte sie nicht sicher verarbeiten."
    reason = "GOAL_SEARCH_SOLVER_ERROR"
    failed_at = "goal_search_solver"
    message = "Goal-search solver failed."
    if solver_result.get("reason") == "TASK_SPEC_INVALID":
        reason = "TASK_SPEC_INVALID"
        failed_at = "task_spec_validation"
        message = "TaskSpec validation failed."
    trace = safe_shutdown_trace(
        pipeline=_GOAL_SEARCH_PIPELINE,
        mode=_GOAL_SEARCH_MODE,
        user_input=text,
        normalized_input=normalized_input,
        failed_at=failed_at,
        reason=reason,
        message=message,
        output=output,
        extra=trace_extra,
    )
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


def _normalize_solver_options_input(solver_options: Any) -> tuple[dict[str, Any], str | None]:
    if solver_options is None:
        return {}, None
    if not isinstance(solver_options, dict):
        return {}, "RUNTIME_PIPELINE_INVALID_OPTIONS"

    normalized: dict[str, Any] = {}
    for key in _ALLOWED_SOLVER_OPTION_KEYS:
        if key in solver_options:
            normalized[key] = solver_options[key]
    return normalized, None
