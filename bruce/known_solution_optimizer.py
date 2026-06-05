from __future__ import annotations

from collections import deque
from typing import Any

from .known_solution import (
    KNOWN_SOLUTION_ERROR_CODES,
    calculate_solution_cost,
    validate_known_solution_spec,
    validate_solution_path,
)
from .trace_logger import build_canonical_trace


def optimize_known_solution(spec: Any) -> dict[str, Any]:
    validation = validate_known_solution_spec(spec)
    if validation.get("status") != "ok":
        errors = validation.get("errors", [])
        reason = _first_error_code(errors) or KNOWN_SOLUTION_ERROR_CODES["INVALID_STEP"]
        return {
            "status": "error",
            "reason": reason,
            "errors": errors,
            "trace": _build_error_trace(spec=spec, reason=reason, errors=errors, failed_at="spec_validation"),
        }

    normalized = validation["normalized_spec"]
    assert isinstance(normalized, dict)

    problem_id = normalized["problem_id"]
    start = normalized["start"]
    target = normalized["target"]
    known_solution_steps = normalized["known_solution"]
    rewrite_rules = normalized["rewrite_rules"]
    optimization_goal = normalized["optimization_goal"]
    limits = normalized["limits"]

    known_path = _known_solution_to_path(start=start, known_solution=known_solution_steps)
    known_validation = validate_solution_path(known_path, rewrite_rules)
    if known_validation.get("status") != "ok":
        errors = known_validation.get("errors", [])
        return {
            "status": "error",
            "reason": KNOWN_SOLUTION_ERROR_CODES["BROKEN_CHAIN"],
            "errors": errors,
            "trace": _build_error_trace(
                spec=normalized,
                reason=KNOWN_SOLUTION_ERROR_CODES["BROKEN_CHAIN"],
                errors=errors,
                failed_at="known_solution_validation",
            ),
        }

    known_cost = calculate_solution_cost(known_path)
    search = _bfs_minimize_steps(
        start=start,
        target=target,
        rewrite_rules=rewrite_rules,
        limits=limits,
    )

    search_summary = search["search_summary"]
    if search["status"] == "partial":
        return {
            "status": "partial",
            "problem_id": problem_id,
            "optimization_goal": optimization_goal,
            "known_solution_valid": True,
            "known_cost": known_cost,
            "optimized_solution_valid": False,
            "optimized_cost": None,
            "improvement": {"steps_saved": 0},
            "known_solution": _path_to_edges(known_path),
            "optimized_solution": [],
            "search_summary": search_summary,
            "reason": KNOWN_SOLUTION_ERROR_CODES["LIMIT_REACHED"],
            "trace": _build_trace(
                problem_id=problem_id,
                optimization_goal=optimization_goal,
                known_solution_valid=True,
                optimized_solution_valid=False,
                known_steps=known_cost["steps"],
                optimized_steps=None,
                search_summary=search_summary,
            ),
        }

    optimized_path = search.get("path")
    if not isinstance(optimized_path, list):
        return {
            "status": "not_found",
            "problem_id": problem_id,
            "optimization_goal": optimization_goal,
            "known_solution_valid": True,
            "known_cost": known_cost,
            "optimized_solution_valid": False,
            "optimized_cost": None,
            "improvement": {"steps_saved": 0},
            "known_solution": _path_to_edges(known_path),
            "optimized_solution": [],
            "search_summary": search_summary,
            "reason": KNOWN_SOLUTION_ERROR_CODES["NO_PATH_FOUND"],
            "trace": _build_trace(
                problem_id=problem_id,
                optimization_goal=optimization_goal,
                known_solution_valid=True,
                optimized_solution_valid=False,
                known_steps=known_cost["steps"],
                optimized_steps=None,
                search_summary=search_summary,
            ),
        }

    optimized_validation = validate_solution_path(optimized_path, rewrite_rules)
    if optimized_validation.get("status") != "ok":
        return {
            "status": "error",
            "reason": KNOWN_SOLUTION_ERROR_CODES["UNKNOWN_RULE"],
            "errors": optimized_validation.get("errors", []),
            "trace": _build_trace(
                problem_id=problem_id,
                optimization_goal=optimization_goal,
                known_solution_valid=True,
                optimized_solution_valid=False,
                known_steps=known_cost["steps"],
                optimized_steps=None,
                search_summary=search_summary,
            ),
        }

    optimized_cost = calculate_solution_cost(optimized_path)
    steps_saved = known_cost["steps"] - optimized_cost["steps"]
    improved = steps_saved > 0
    status = "improved" if improved else "no_improvement"

    result: dict[str, Any] = {
        "status": status,
        "problem_id": problem_id,
        "optimization_goal": optimization_goal,
        "known_solution_valid": True,
        "known_cost": known_cost,
        "optimized_solution_valid": True,
        "optimized_cost": optimized_cost,
        "improvement": {"steps_saved": max(0, steps_saved)},
        "known_solution": _path_to_edges(known_path),
        "optimized_solution": _path_to_edges(optimized_path),
        "search_summary": search_summary,
        "trace": _build_trace(
            problem_id=problem_id,
            optimization_goal=optimization_goal,
            known_solution_valid=True,
            optimized_solution_valid=True,
            known_steps=known_cost["steps"],
            optimized_steps=optimized_cost["steps"],
            search_summary=search_summary,
        ),
    }

    if not improved:
        result["reason"] = "NO_SHORTER_PATH_FOUND_WITHIN_LIMITS"
    return result


def _bfs_minimize_steps(
    *,
    start: str,
    target: str,
    rewrite_rules: list[dict[str, str]],
    limits: dict[str, int],
) -> dict[str, Any]:
    adjacency: dict[str, list[str]] = {}
    for rule in rewrite_rules:
        src = rule["from"]
        dst = rule["to"]
        adjacency.setdefault(src, [])
        if dst not in adjacency[src]:
            adjacency[src].append(dst)

    queue: deque[list[str]] = deque([[start]])
    best_depth_by_state: dict[str, int] = {start: 0}
    visited_states = 1
    expanded_paths = 0

    while queue:
        if expanded_paths >= limits["max_paths"]:
            return {
                "status": "partial",
                "path": None,
                "search_summary": {
                    "visited_states": visited_states,
                    "expanded_paths": expanded_paths,
                    "complete": False,
                    "reason": KNOWN_SOLUTION_ERROR_CODES["LIMIT_REACHED"],
                },
            }

        path = queue.popleft()
        node = path[-1]
        depth = len(path) - 1

        if node == target:
            return {
                "status": "found",
                "path": path,
                "search_summary": {
                    "visited_states": visited_states,
                    "expanded_paths": expanded_paths,
                    "complete": True,
                    "reason": None,
                },
            }

        if depth >= limits["max_steps"]:
            continue

        for nxt in adjacency.get(node, []):
            next_depth = depth + 1
            prior_depth = best_depth_by_state.get(nxt)
            if prior_depth is not None and prior_depth <= next_depth:
                continue

            if prior_depth is None:
                if visited_states >= limits["max_visited_states"]:
                    return {
                        "status": "partial",
                        "path": None,
                        "search_summary": {
                            "visited_states": visited_states,
                            "expanded_paths": expanded_paths,
                            "complete": False,
                            "reason": KNOWN_SOLUTION_ERROR_CODES["LIMIT_REACHED"],
                        },
                    }
                visited_states += 1

            best_depth_by_state[nxt] = next_depth
            queue.append(path + [nxt])
            expanded_paths += 1

    return {
        "status": "not_found",
        "path": None,
        "search_summary": {
            "visited_states": visited_states,
            "expanded_paths": expanded_paths,
            "complete": True,
            "reason": KNOWN_SOLUTION_ERROR_CODES["NO_PATH_FOUND"],
        },
    }


def _known_solution_to_path(*, start: str, known_solution: list[dict[str, str]]) -> list[str]:
    path = [start]
    for step in known_solution:
        path.append(step["to"])
    return path


def _path_to_edges(path: list[str]) -> list[str]:
    edges: list[str] = []
    for idx in range(len(path) - 1):
        edges.append(f"{path[idx]} -> {path[idx + 1]}")
    return edges


def _first_error_code(errors: list[dict[str, Any]]) -> str | None:
    for error in errors:
        code = error.get("code")
        if isinstance(code, str):
            return code
    return None


def _build_trace(
    *,
    problem_id: str,
    optimization_goal: str,
    known_solution_valid: bool,
    optimized_solution_valid: bool,
    known_steps: int,
    optimized_steps: int | None,
    search_summary: dict[str, Any],
) -> dict[str, Any]:
    status = "success" if optimized_solution_valid else "partial"
    trace = build_canonical_trace(
        pipeline="known_solution_optimizer",
        mode="known_solution_optimizer",
        status=status,
        user_input={"problem_id": problem_id, "optimization_goal": optimization_goal},
        normalized_input={"problem_id": problem_id, "optimization_goal": optimization_goal},
        result={"known_steps": known_steps, "optimized_steps": optimized_steps},
        output={"optimized_solution_valid": optimized_solution_valid},
        verification={
            "known_solution_valid": known_solution_valid,
            "optimized_solution_valid": optimized_solution_valid,
        },
        claim_scope="within_provided_rules_only",
        extra={
            "problem_id": problem_id,
            "optimization_goal": optimization_goal,
            "known_solution_valid": known_solution_valid,
            "optimized_solution_valid": optimized_solution_valid,
            "known_steps": known_steps,
            "optimized_steps": optimized_steps,
            "search_summary": search_summary,
            "solver_summary": search_summary,
            "limits": "provided_spec_limits",
            "visited_states": search_summary.get("visited_states"),
            "complete": search_summary.get("complete"),
        },
    )
    trace.update({
        "pipeline": "known_solution_optimizer",
        "verifier": "explicit_rewrite_rule_graph",
        "problem_id": problem_id,
        "optimization_goal": optimization_goal,
        "known_solution_valid": known_solution_valid,
        "optimized_solution_valid": optimized_solution_valid,
        "known_steps": known_steps,
        "optimized_steps": optimized_steps,
        "claim_scope": "within_provided_rules_only",
        "search_summary": search_summary,
    })
    return trace


def _build_error_trace(
    *,
    spec: Any,
    reason: str,
    errors: list[dict[str, Any]],
    failed_at: str,
) -> dict[str, Any]:
    trace = build_canonical_trace(
        pipeline="known_solution_optimizer",
        mode="known_solution_optimizer",
        status="safe_shutdown",
        user_input=spec,
        normalized_input="missing",
        failed_at=failed_at,
        safe_shutdown_reason=reason,
        error_code=reason,
        error_message=reason,
        result=None,
        output=None,
        verification={
            "known_solution_valid": False,
            "optimized_solution_valid": False,
        },
        claim_scope="no_claim_safe_shutdown",
        extra={
            "known_solution_valid": False,
            "optimized_solution_valid": False,
            "errors": errors,
        },
    )
    return trace
