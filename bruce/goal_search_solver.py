from __future__ import annotations

from collections import deque
from time import monotonic
from typing import Any

from .task_spec import validate_task_spec

GOAL_SEARCH_CANONICAL_OPERATION_ORDER = ("add", "subtract", "multiply", "divide")
DEFAULT_MAX_VISITED_STATES = 10_000
DEFAULT_MAX_SOLUTIONS = 100

_POLICY_ALIASES = {
    "all": "all_within_limits",
    "all_within_limits": "all_within_limits",
    "time_limited": "time_limited",
    "time": "time_limited",
    "first": "first",
    "shortest": "shortest",
}


PRUNING_CODES = {
    "NEGATIVE_STATE_NOT_ALLOWED": "NEGATIVE_STATE_NOT_ALLOWED",
    "NON_INTEGER_DIVISION_SKIPPED": "NON_INTEGER_DIVISION_SKIPPED",
    "DIVISION_BY_ZERO_SKIPPED": "DIVISION_BY_ZERO_SKIPPED",
    "MAX_STEPS_REACHED": "MAX_STEPS_REACHED",
    "STATE_ALREADY_VISITED": "STATE_ALREADY_VISITED",
    "MAX_SOLUTIONS_REACHED": "MAX_SOLUTIONS_REACHED",
    "SEARCH_TIME_LIMIT_REACHED": "SEARCH_TIME_LIMIT_REACHED",
    "SEARCH_VISITED_STATE_LIMIT_REACHED": "SEARCH_VISITED_STATE_LIMIT_REACHED",
    "NO_OPERATIONAL_EFFECT_SKIPPED": "NO_OPERATIONAL_EFFECT_SKIPPED",
}


def solve_goal_search(
    task_spec: Any,
    solver_options: dict[str, Any] | None = None,
    max_visited_states: int | None = None,
) -> dict[str, Any]:
    validation = validate_task_spec(task_spec)
    options = _normalize_solver_options(solver_options=solver_options, legacy_max_visited_states=max_visited_states)
    if options.get("error"):
        return _error_result(
            task_spec=task_spec,
            validation=validation,
            reason="UNSUPPORTED_SOLUTION_POLICY",
            solution_policy=options.get("solution_policy", "first"),
        )

    if validation.get("status") != "ok":
        return _error_result(
            task_spec=task_spec,
            validation=validation,
            reason="TASK_SPEC_INVALID",
            solution_policy=options["solution_policy"],
        )

    normalized = validation.get("normalized_task_spec") or {}
    if normalized.get("subject") != "math" or normalized.get("intent") != "goal_search":
        return _error_result(
            task_spec=normalized,
            validation=validation,
            reason="UNSUPPORTED_TASK_SPEC",
            solution_policy=options["solution_policy"],
        )

    start = normalized["start"]
    target = normalized["target"]
    constraints = normalized.get("constraints", {})
    integer_only = bool(constraints.get("integer_only", True))
    allow_negative = bool(constraints.get("allow_negative", False))

    effective_max_steps = options.get("max_steps")
    if not isinstance(effective_max_steps, int) or effective_max_steps <= 0:
        effective_max_steps = int(normalized["max_steps"])
    enumerate_alternatives = options["solution_policy"] in {"all_within_limits", "time_limited"}
    operation_order = (
        ("multiply", "add", "subtract", "divide")
        if enumerate_alternatives
        else GOAL_SEARCH_CANONICAL_OPERATION_ORDER
    )
    ordered_operations = [op for op in operation_order if op in normalized.get("allowed_operations", [])]
    if not ordered_operations:
        return _error_result(
            task_spec=normalized,
            validation=validation,
            reason="UNSUPPORTED_OPERATION",
            solution_policy=options["solution_policy"],
        )

    operand_limit = _compute_operand_limit(start=start, target=target)
    queue: deque[tuple[int | float, list[dict[str, Any]]]] = deque()
    queue.append((start, []))
    best_depth_by_state: dict[int | float, int] = {start: 0}
    visited_state_depth: set[tuple[int | float, int]] = {(start, 0)}

    expanded_paths = 0
    pruned_paths = 0
    pruning_summary = _new_pruning_summary()
    solutions: list[dict[str, Any]] = []

    time_limit_seconds = options.get("time_limit_seconds")
    deadline = monotonic() + time_limit_seconds if isinstance(time_limit_seconds, (int, float)) else None

    while queue:
        if _time_limit_reached(deadline):
            pruning_summary[PRUNING_CODES["SEARCH_TIME_LIMIT_REACHED"]] += 1
            return _finalize_result(
                start=start,
                target=target,
                status="partial",
                reason="SEARCH_TIME_LIMIT_REACHED",
                solution_policy=options["solution_policy"],
                complete=False,
                solutions=solutions,
                max_steps=effective_max_steps,
                max_solutions=options["max_solutions"],
                max_visited_states=options["max_visited_states"],
                operand_limit=operand_limit,
                visited_states=len(visited_state_depth) if enumerate_alternatives else len(best_depth_by_state),
                expanded_paths=expanded_paths,
                pruned_paths=pruned_paths,
                pruning_summary=pruning_summary,
                task_spec_validation=validation,
            )

        value, steps = queue.popleft()

        if value == target:
            solution = _build_solution(steps=steps, target=target, index=len(solutions) + 1)
            solutions.append(solution)

            if options["solution_policy"] in {"first", "shortest"}:
                return _finalize_result(
                    start=start,
                    target=target,
                    status="success",
                    reason=None,
                    solution_policy=options["solution_policy"],
                    complete=True,
                    solutions=solutions,
                    max_steps=effective_max_steps,
                    max_solutions=options["max_solutions"],
                    max_visited_states=options["max_visited_states"],
                    operand_limit=operand_limit,
                    visited_states=len(visited_state_depth) if enumerate_alternatives else len(best_depth_by_state),
                    expanded_paths=expanded_paths,
                    pruned_paths=pruned_paths,
                    pruning_summary=pruning_summary,
                    task_spec_validation=validation,
                )

            if len(solutions) >= options["max_solutions"]:
                pruning_summary[PRUNING_CODES["MAX_SOLUTIONS_REACHED"]] += 1
                return _finalize_result(
                    start=start,
                    target=target,
                    status="partial",
                    reason="MAX_SOLUTIONS_REACHED",
                    solution_policy=options["solution_policy"],
                    complete=False,
                    solutions=solutions,
                    max_steps=effective_max_steps,
                    max_solutions=options["max_solutions"],
                    max_visited_states=options["max_visited_states"],
                    operand_limit=operand_limit,
                    visited_states=len(visited_state_depth) if enumerate_alternatives else len(best_depth_by_state),
                    expanded_paths=expanded_paths,
                    pruned_paths=pruned_paths,
                    pruning_summary=pruning_summary,
                    task_spec_validation=validation,
                )

        if len(steps) >= effective_max_steps:
            pruned_paths += 1
            pruning_summary[PRUNING_CODES["MAX_STEPS_REACHED"]] += 1
            continue

        for operation in ordered_operations:
            for operand in range(1, operand_limit + 1):
                if _time_limit_reached(deadline):
                    pruning_summary[PRUNING_CODES["SEARCH_TIME_LIMIT_REACHED"]] += 1
                    return _finalize_result(
                        start=start,
                        target=target,
                        status="partial",
                        reason="SEARCH_TIME_LIMIT_REACHED",
                        solution_policy=options["solution_policy"],
                        complete=False,
                        solutions=solutions,
                        max_steps=effective_max_steps,
                        max_solutions=options["max_solutions"],
                        max_visited_states=options["max_visited_states"],
                        operand_limit=operand_limit,
                        visited_states=len(visited_state_depth) if enumerate_alternatives else len(best_depth_by_state),
                        expanded_paths=expanded_paths,
                        pruned_paths=pruned_paths,
                        pruning_summary=pruning_summary,
                        task_spec_validation=validation,
                    )

                applied, skip_reason = _apply_operation(
                    before=value,
                    operation=operation,
                    operand=operand,
                    integer_only=integer_only,
                )
                if skip_reason is not None:
                    pruned_paths += 1
                    pruning_summary[skip_reason] += 1
                    continue

                after = applied
                assert after is not None

                if not allow_negative and after < 0:
                    pruned_paths += 1
                    pruning_summary[PRUNING_CODES["NEGATIVE_STATE_NOT_ALLOWED"]] += 1
                    continue

                if integer_only:
                    after = int(after)

                next_depth = len(steps) + 1
                if enumerate_alternatives:
                    state_depth = (after, next_depth)
                    if state_depth not in visited_state_depth:
                        if len(visited_state_depth) >= options["max_visited_states"]:
                            pruning_summary[PRUNING_CODES["SEARCH_VISITED_STATE_LIMIT_REACHED"]] += 1
                            return _finalize_result(
                                start=start,
                                target=target,
                                status="partial",
                                reason="SEARCH_VISITED_STATE_LIMIT_REACHED",
                                solution_policy=options["solution_policy"],
                                complete=False,
                                solutions=solutions,
                                max_steps=effective_max_steps,
                                max_solutions=options["max_solutions"],
                                max_visited_states=options["max_visited_states"],
                                operand_limit=operand_limit,
                                visited_states=len(visited_state_depth),
                                expanded_paths=expanded_paths,
                                pruned_paths=pruned_paths,
                                pruning_summary=pruning_summary,
                                task_spec_validation=validation,
                            )
                        visited_state_depth.add(state_depth)
                else:
                    existing_depth = best_depth_by_state.get(after)
                    if existing_depth is not None and existing_depth < next_depth:
                        pruned_paths += 1
                        pruning_summary[PRUNING_CODES["STATE_ALREADY_VISITED"]] += 1
                        continue

                    if existing_depth is None and len(best_depth_by_state) >= options["max_visited_states"]:
                        pruning_summary[PRUNING_CODES["SEARCH_VISITED_STATE_LIMIT_REACHED"]] += 1
                        return _finalize_result(
                            start=start,
                            target=target,
                            status="partial",
                            reason="SEARCH_VISITED_STATE_LIMIT_REACHED",
                            solution_policy=options["solution_policy"],
                            complete=False,
                            solutions=solutions,
                            max_steps=effective_max_steps,
                            max_solutions=options["max_solutions"],
                            max_visited_states=options["max_visited_states"],
                            operand_limit=operand_limit,
                            visited_states=len(visited_state_depth) if enumerate_alternatives else len(best_depth_by_state),
                            expanded_paths=expanded_paths,
                            pruned_paths=pruned_paths,
                            pruning_summary=pruning_summary,
                            task_spec_validation=validation,
                        )

                    if existing_depth is None or next_depth < existing_depth:
                        best_depth_by_state[after] = next_depth

                step = {
                    "operation": operation,
                    "operand": operand,
                    "before": value,
                    "after": after,
                    "expression": _render_expression(before=value, operation=operation, operand=operand, after=after),
                }
                queue.append((after, steps + [step]))
                expanded_paths += 1

    status = "success" if solutions else "not_found"
    reason = None if solutions else "NO_SOLUTION_WITHIN_LIMITS"
    visited_states = len(visited_state_depth) if enumerate_alternatives else len(best_depth_by_state)
    return _finalize_result(
        start=start,
        target=target,
        status=status,
        reason=reason,
        solution_policy=options["solution_policy"],
        complete=True,
        solutions=solutions,
        max_steps=effective_max_steps,
        max_solutions=options["max_solutions"],
        max_visited_states=options["max_visited_states"],
        operand_limit=operand_limit,
        visited_states=visited_states,
        expanded_paths=expanded_paths,
        pruned_paths=pruned_paths,
        pruning_summary=pruning_summary,
        task_spec_validation=validation,
    )


def build_goal_search_solver_trace(solver_result: dict[str, Any]) -> dict[str, Any]:
    return {
        "goal_search_solver": {
            "status": solver_result.get("status"),
            "solution_policy": solver_result.get("solution_policy"),
            "start": solver_result.get("start"),
            "target": solver_result.get("target"),
            "steps_used": solver_result.get("steps_used"),
            "solutions_found": solver_result.get("solutions_found"),
            "complete": solver_result.get("complete"),
            "visited_states": solver_result.get("visited_states"),
            "reason": solver_result.get("reason"),
        }
    }


def _error_result(
    task_spec: Any,
    validation: dict[str, Any],
    reason: str,
    solution_policy: str,
) -> dict[str, Any]:
    start = task_spec.get("start") if isinstance(task_spec, dict) else None
    target = task_spec.get("target") if isinstance(task_spec, dict) else None
    max_steps = task_spec.get("max_steps") if isinstance(task_spec, dict) else None
    return {
        "status": "error",
        "solution_policy": solution_policy,
        "complete": False,
        "start": start,
        "target": target,
        "steps": [],
        "result": None,
        "steps_used": 0,
        "solutions": [],
        "solutions_found": 0,
        "visited_states": 0,
        "expanded_paths": 0,
        "pruned_paths": 0,
        "pruning_summary": _new_pruning_summary(),
        "max_steps": max_steps,
        "max_solutions": None,
        "max_visited_states": None,
        "operand_limit": None,
        "reason": reason,
        "task_spec_validation": validation,
    }


def _new_pruning_summary() -> dict[str, int]:
    return {
        PRUNING_CODES["NEGATIVE_STATE_NOT_ALLOWED"]: 0,
        PRUNING_CODES["NON_INTEGER_DIVISION_SKIPPED"]: 0,
        PRUNING_CODES["DIVISION_BY_ZERO_SKIPPED"]: 0,
        PRUNING_CODES["MAX_STEPS_REACHED"]: 0,
        PRUNING_CODES["STATE_ALREADY_VISITED"]: 0,
        PRUNING_CODES["MAX_SOLUTIONS_REACHED"]: 0,
        PRUNING_CODES["SEARCH_TIME_LIMIT_REACHED"]: 0,
        PRUNING_CODES["SEARCH_VISITED_STATE_LIMIT_REACHED"]: 0,
        PRUNING_CODES["NO_OPERATIONAL_EFFECT_SKIPPED"]: 0,
    }


def _normalize_solver_options(
    solver_options: dict[str, Any] | None,
    legacy_max_visited_states: int | None,
) -> dict[str, Any]:
    raw = solver_options if isinstance(solver_options, dict) else {}
    raw_policy = raw.get("solution_policy", "first")
    if not isinstance(raw_policy, str):
        raw_policy = "first"
    policy = _POLICY_ALIASES.get(raw_policy.strip().lower())
    if policy is None:
        return {"error": "UNSUPPORTED_SOLUTION_POLICY", "solution_policy": "first"}

    max_solutions = raw.get("max_solutions")
    if not isinstance(max_solutions, int) or max_solutions <= 0:
        max_solutions = DEFAULT_MAX_SOLUTIONS

    max_steps = raw.get("max_steps")
    if not isinstance(max_steps, int) or max_steps <= 0:
        max_steps = None

    option_max_states = raw.get("max_visited_states")
    if not isinstance(option_max_states, int) or option_max_states <= 0:
        option_max_states = None
    final_max_states = option_max_states
    if final_max_states is None and isinstance(legacy_max_visited_states, int) and legacy_max_visited_states > 0:
        final_max_states = legacy_max_visited_states
    if final_max_states is None:
        final_max_states = DEFAULT_MAX_VISITED_STATES

    time_limit_seconds = raw.get("time_limit_seconds")
    if isinstance(time_limit_seconds, bool) or not isinstance(time_limit_seconds, (int, float)) or time_limit_seconds <= 0:
        time_limit_seconds = None

    return {
        "solution_policy": policy,
        "max_solutions": max_solutions,
        "max_steps": max_steps,
        "max_visited_states": final_max_states,
        "time_limit_seconds": float(time_limit_seconds) if time_limit_seconds is not None else None,
    }


def _finalize_result(
    *,
    start: int | float,
    target: int | float,
    status: str,
    reason: str | None,
    solution_policy: str,
    complete: bool,
    solutions: list[dict[str, Any]],
    max_steps: int,
    max_solutions: int,
    max_visited_states: int,
    operand_limit: int,
    visited_states: int,
    expanded_paths: int,
    pruned_paths: int,
    pruning_summary: dict[str, int],
    task_spec_validation: dict[str, Any],
) -> dict[str, Any]:
    first_solution = solutions[0] if solutions else None
    steps = first_solution.get("steps", []) if isinstance(first_solution, dict) else []
    result = first_solution.get("result") if isinstance(first_solution, dict) else None
    steps_used = first_solution.get("steps_used", 0) if isinstance(first_solution, dict) else 0
    return {
        "status": status,
        "solution_policy": solution_policy,
        "complete": complete,
        "start": start,
        "target": target,
        "steps": steps,
        "result": result,
        "steps_used": steps_used,
        "solutions": solutions,
        "solutions_found": len(solutions),
        "visited_states": visited_states,
        "expanded_paths": expanded_paths,
        "pruned_paths": pruned_paths,
        "pruning_summary": pruning_summary,
        "max_steps": max_steps,
        "max_solutions": max_solutions,
        "max_visited_states": max_visited_states,
        "operand_limit": operand_limit,
        "reason": reason,
        "task_spec_validation": task_spec_validation,
    }


def _build_solution(steps: list[dict[str, Any]], target: int | float, index: int) -> dict[str, Any]:
    return {
        "solution_id": f"SOL-{index:03d}",
        "steps": steps,
        "steps_used": len(steps),
        "result": target,
    }


def _compute_operand_limit(start: int | float, target: int | float) -> int:
    raw = max(abs(start), abs(target), abs(target - start), 1)
    return max(1, int(raw))


def _apply_operation(
    before: int | float,
    operation: str,
    operand: int,
    integer_only: bool,
) -> tuple[int | float | None, str | None]:
    if operation == "multiply" and operand == 1:
        return None, PRUNING_CODES["NO_OPERATIONAL_EFFECT_SKIPPED"]
    if operation == "divide" and operand == 1:
        return None, PRUNING_CODES["NO_OPERATIONAL_EFFECT_SKIPPED"]

    if operation == "add":
        return before + operand, None
    if operation == "subtract":
        return before - operand, None
    if operation == "multiply":
        return before * operand, None
    if operation == "divide":
        if operand == 0:
            return None, PRUNING_CODES["DIVISION_BY_ZERO_SKIPPED"]
        divided = before / operand
        if integer_only and not float(divided).is_integer():
            return None, PRUNING_CODES["NON_INTEGER_DIVISION_SKIPPED"]
        return divided, None
    return None, PRUNING_CODES["STATE_ALREADY_VISITED"]


def _render_expression(before: int | float, operation: str, operand: int, after: int | float) -> str:
    symbol_by_operation = {
        "add": "+",
        "subtract": "-",
        "multiply": "*",
        "divide": "/",
    }
    symbol = symbol_by_operation.get(operation, "?")
    return f"{before} {symbol} {operand} = {after}"


def _time_limit_reached(deadline: float | None) -> bool:
    return deadline is not None and monotonic() >= deadline
