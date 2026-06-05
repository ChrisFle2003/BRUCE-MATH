from __future__ import annotations

from typing import Any

KNOWN_SOLUTION_ERROR_CODES = {
    "NOT_OBJECT": "KNOWN_SOLUTION_NOT_OBJECT",
    "MISSING_FIELD": "KNOWN_SOLUTION_MISSING_FIELD",
    "UNKNOWN_SUBJECT": "KNOWN_SOLUTION_UNKNOWN_SUBJECT",
    "UNKNOWN_INTENT": "KNOWN_SOLUTION_UNKNOWN_INTENT",
    "INVALID_STEP": "KNOWN_SOLUTION_INVALID_STEP",
    "UNKNOWN_RULE": "KNOWN_SOLUTION_UNKNOWN_RULE",
    "BROKEN_CHAIN": "KNOWN_SOLUTION_BROKEN_CHAIN",
    "INVALID_LIMIT": "KNOWN_SOLUTION_INVALID_LIMIT",
    "UNSUPPORTED_OPTIMIZATION_GOAL": "KNOWN_SOLUTION_UNSUPPORTED_OPTIMIZATION_GOAL",
    "NO_PATH_FOUND": "KNOWN_SOLUTION_NO_PATH_FOUND",
    "LIMIT_REACHED": "KNOWN_SOLUTION_LIMIT_REACHED",
}

SUPPORTED_SUBJECT = "math"
SUPPORTED_INTENT = "known_solution_optimization"
SUPPORTED_OPTIMIZATION_GOAL = "minimize_steps"

DEFAULT_LIMITS = {
    "max_steps": 10,
    "max_paths": 100,
    "max_visited_states": 1000,
}

MAX_LIMITS = {
    "max_steps": 100,
    "max_paths": 100_000,
    "max_visited_states": 100_000,
}


def validate_known_solution_spec(spec: Any) -> dict[str, Any]:
    errors: list[dict[str, Any]] = []
    if not isinstance(spec, dict):
        errors.append(
            _error(
                code=KNOWN_SOLUTION_ERROR_CODES["NOT_OBJECT"],
                field="spec",
                message="KnownSolutionSpec must be an object.",
            )
        )
        return {"status": "error", "errors": errors, "normalized_spec": None}

    for field in (
        "subject",
        "intent",
        "problem_id",
        "start",
        "target",
        "known_solution",
        "rewrite_rules",
        "optimization_goal",
    ):
        if field not in spec:
            errors.append(
                _error(
                    code=KNOWN_SOLUTION_ERROR_CODES["MISSING_FIELD"],
                    field=field,
                    message=f"Required field is missing: {field}",
                )
            )

    if errors:
        return {"status": "error", "errors": errors, "normalized_spec": None}

    subject = spec.get("subject")
    if subject != SUPPORTED_SUBJECT:
        errors.append(
            _error(
                code=KNOWN_SOLUTION_ERROR_CODES["UNKNOWN_SUBJECT"],
                field="subject",
                message=f"Unsupported subject: {subject!r}",
            )
        )

    intent = spec.get("intent")
    if intent != SUPPORTED_INTENT:
        errors.append(
            _error(
                code=KNOWN_SOLUTION_ERROR_CODES["UNKNOWN_INTENT"],
                field="intent",
                message=f"Unsupported intent: {intent!r}",
            )
        )

    problem_id = spec.get("problem_id")
    if not isinstance(problem_id, str) or not problem_id.strip():
        errors.append(
            _error(
                code=KNOWN_SOLUTION_ERROR_CODES["MISSING_FIELD"],
                field="problem_id",
                message="problem_id must be a non-empty string.",
            )
        )

    start = spec.get("start")
    target = spec.get("target")
    if not isinstance(start, str) or not start.strip():
        errors.append(
            _error(
                code=KNOWN_SOLUTION_ERROR_CODES["MISSING_FIELD"],
                field="start",
                message="start must be a non-empty string.",
            )
        )
    if not isinstance(target, str) or not target.strip():
        errors.append(
            _error(
                code=KNOWN_SOLUTION_ERROR_CODES["MISSING_FIELD"],
                field="target",
                message="target must be a non-empty string.",
            )
        )

    known_solution_raw = spec.get("known_solution")
    if not isinstance(known_solution_raw, list):
        errors.append(
            _error(
                code=KNOWN_SOLUTION_ERROR_CODES["MISSING_FIELD"],
                field="known_solution",
                message="known_solution must be a list.",
            )
        )
        known_solution_raw = []

    rewrite_rules_raw = spec.get("rewrite_rules")
    if not isinstance(rewrite_rules_raw, list):
        errors.append(
            _error(
                code=KNOWN_SOLUTION_ERROR_CODES["MISSING_FIELD"],
                field="rewrite_rules",
                message="rewrite_rules must be a list.",
            )
        )
        rewrite_rules_raw = []

    optimization_goal = spec.get("optimization_goal")
    if optimization_goal != SUPPORTED_OPTIMIZATION_GOAL:
        errors.append(
            _error(
                code=KNOWN_SOLUTION_ERROR_CODES["UNSUPPORTED_OPTIMIZATION_GOAL"],
                field="optimization_goal",
                message=f"Unsupported optimization_goal: {optimization_goal!r}",
            )
        )

    limits = _parse_limits(spec.get("limits"), errors)
    rules, rule_index = _parse_rules(rewrite_rules_raw, errors)
    known_solution = _parse_known_solution_steps(known_solution_raw, errors)

    if not errors:
        chain_error = _validate_known_solution_chain(start=str(start), target=str(target), known_solution=known_solution)
        if chain_error is not None:
            errors.append(chain_error)

    if not errors:
        for step in known_solution:
            rule_id = step["rule"]
            rule = rule_index.get(rule_id)
            if rule is None:
                errors.append(
                    _error(
                        code=KNOWN_SOLUTION_ERROR_CODES["UNKNOWN_RULE"],
                        field="known_solution.rule",
                        message=f"Known solution references unknown rule: {rule_id}",
                    )
                )
                continue
            if rule["from"] != step["from"] or rule["to"] != step["to"]:
                errors.append(
                    _error(
                        code=KNOWN_SOLUTION_ERROR_CODES["BROKEN_CHAIN"],
                        field="known_solution",
                        message=(
                            "Known solution step does not match referenced rule: "
                            f"{rule_id} ({rule['from']} -> {rule['to']})"
                        ),
                    )
                )

    if errors:
        return {"status": "error", "errors": errors, "normalized_spec": None}

    normalized = {
        "subject": SUPPORTED_SUBJECT,
        "intent": SUPPORTED_INTENT,
        "problem_id": str(problem_id),
        "start": str(start),
        "target": str(target),
        "known_solution": known_solution,
        "rewrite_rules": rules,
        "optimization_goal": SUPPORTED_OPTIMIZATION_GOAL,
        "limits": limits,
    }
    return {"status": "ok", "errors": [], "normalized_spec": normalized}


def validate_solution_path(path: list[str], rules: list[dict[str, str]]) -> dict[str, Any]:
    if not isinstance(path, list) or len(path) < 2:
        return {
            "status": "error",
            "errors": [
                _error(
                    code=KNOWN_SOLUTION_ERROR_CODES["INVALID_STEP"],
                    field="path",
                    message="path must contain at least two nodes.",
                )
            ],
        }

    rule_pairs = {(rule["from"], rule["to"]) for rule in rules}
    for idx in range(len(path) - 1):
        edge = (path[idx], path[idx + 1])
        if edge not in rule_pairs:
            return {
                "status": "error",
                "errors": [
                    _error(
                        code=KNOWN_SOLUTION_ERROR_CODES["UNKNOWN_RULE"],
                        field=f"path[{idx}]",
                        message=f"No rewrite rule for edge {edge[0]} -> {edge[1]}",
                    )
                ],
            }

    return {"status": "ok", "errors": []}


def calculate_solution_cost(path: list[str]) -> dict[str, int]:
    if not isinstance(path, list) or len(path) < 2:
        return {"steps": 0}
    return {"steps": len(path) - 1}


def _parse_limits(value: Any, errors: list[dict[str, Any]]) -> dict[str, int]:
    limits = dict(DEFAULT_LIMITS)
    if value is None:
        return limits
    if not isinstance(value, dict):
        errors.append(
            _error(
                code=KNOWN_SOLUTION_ERROR_CODES["INVALID_LIMIT"],
                field="limits",
                message="limits must be an object.",
            )
        )
        return limits

    for key in ("max_steps", "max_paths", "max_visited_states"):
        raw = value.get(key, DEFAULT_LIMITS[key])
        if isinstance(raw, bool) or not isinstance(raw, (int, float)):
            errors.append(
                _error(
                    code=KNOWN_SOLUTION_ERROR_CODES["INVALID_LIMIT"],
                    field=f"limits.{key}",
                    message=f"{key} must be a positive integer.",
                )
            )
            continue
        parsed = int(raw)
        if parsed != raw or parsed <= 0 or parsed > MAX_LIMITS[key]:
            errors.append(
                _error(
                    code=KNOWN_SOLUTION_ERROR_CODES["INVALID_LIMIT"],
                    field=f"limits.{key}",
                    message=f"{key} must be an integer between 1 and {MAX_LIMITS[key]}.",
                )
            )
            continue
        limits[key] = parsed
    return limits


def _parse_rules(rules_raw: list[Any], errors: list[dict[str, Any]]) -> tuple[list[dict[str, str]], dict[str, dict[str, str]]]:
    rules: list[dict[str, str]] = []
    index: dict[str, dict[str, str]] = {}
    for idx, item in enumerate(rules_raw):
        if not isinstance(item, dict):
            errors.append(
                _error(
                    code=KNOWN_SOLUTION_ERROR_CODES["INVALID_STEP"],
                    field=f"rewrite_rules[{idx}]",
                    message="Rule must be an object.",
                )
            )
            continue
        rule_id = item.get("rule_id")
        from_node = item.get("from")
        to_node = item.get("to")
        if not all(isinstance(v, str) and v.strip() for v in (rule_id, from_node, to_node)):
            errors.append(
                _error(
                    code=KNOWN_SOLUTION_ERROR_CODES["INVALID_STEP"],
                    field=f"rewrite_rules[{idx}]",
                    message="rule_id, from, and to must be non-empty strings.",
                )
            )
            continue
        normalized = {"rule_id": rule_id.strip(), "from": from_node.strip(), "to": to_node.strip()}
        rules.append(normalized)
        index[normalized["rule_id"]] = normalized
    return rules, index


def _parse_known_solution_steps(steps_raw: list[Any], errors: list[dict[str, Any]]) -> list[dict[str, str]]:
    steps: list[dict[str, str]] = []
    for idx, item in enumerate(steps_raw):
        if not isinstance(item, dict):
            errors.append(
                _error(
                    code=KNOWN_SOLUTION_ERROR_CODES["INVALID_STEP"],
                    field=f"known_solution[{idx}]",
                    message="Known solution step must be an object.",
                )
            )
            continue
        from_node = item.get("from")
        to_node = item.get("to")
        rule = item.get("rule")
        if not all(isinstance(v, str) and v.strip() for v in (from_node, to_node, rule)):
            errors.append(
                _error(
                    code=KNOWN_SOLUTION_ERROR_CODES["INVALID_STEP"],
                    field=f"known_solution[{idx}]",
                    message="Known solution step requires non-empty from, to, rule.",
                )
            )
            continue
        step_id = item.get("step_id")
        normalized = {
            "step_id": step_id.strip() if isinstance(step_id, str) and step_id.strip() else f"S{idx + 1}",
            "from": from_node.strip(),
            "to": to_node.strip(),
            "rule": rule.strip(),
        }
        steps.append(normalized)
    return steps


def _validate_known_solution_chain(
    *,
    start: str,
    target: str,
    known_solution: list[dict[str, str]],
) -> dict[str, Any] | None:
    current = start
    for idx, step in enumerate(known_solution):
        if step["from"] != current:
            return _error(
                code=KNOWN_SOLUTION_ERROR_CODES["BROKEN_CHAIN"],
                field=f"known_solution[{idx}]",
                message=f"Broken chain: expected from={current}, got from={step['from']}.",
            )
        current = step["to"]
    if current != target:
        return _error(
            code=KNOWN_SOLUTION_ERROR_CODES["BROKEN_CHAIN"],
            field="known_solution",
            message=f"Broken chain: last node is {current}, expected target {target}.",
        )
    return None


def _error(code: str, field: str, message: str) -> dict[str, Any]:
    return {"code": code, "field": field, "message": message}
