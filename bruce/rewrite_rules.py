from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .expression import ExpressionNode, analyze_expression, expression_from_dict, expression_to_string
from .versioning import get_core_component_versions


@dataclass(frozen=True)
class RewriteRule:
    rule_id: str
    version: str
    description: str


RULES_IN_ORDER = [
    RewriteRule("additive_identity_right", "v1", "x + 0 -> x"),
    RewriteRule("additive_identity_left", "v1", "0 + x -> x"),
    RewriteRule("multiplicative_identity_right", "v1", "x * 1 -> x"),
    RewriteRule("multiplicative_identity_left", "v1", "1 * x -> x"),
    RewriteRule("multiplicative_zero_right", "v1", "x * 0 -> 0"),
    RewriteRule("multiplicative_zero_left", "v1", "0 * x -> 0"),
]

_RULE_IDS = {rule.rule_id for rule in RULES_IN_ORDER}
_BINARY_NODE_TYPES = {"add", "sub", "mul", "div", "pow"}
DEFAULT_REWRITE_MAX_PASSES = 3
HARD_MAX_REWRITE_PASSES = 10


def is_number(node: Any, value: int | float) -> bool:
    return isinstance(node, ExpressionNode) and node.node_type == "number" and node.value == value


def is_zero(node: Any) -> bool:
    return is_number(node, 0)


def is_one(node: Any) -> bool:
    return is_number(node, 1)


def clone_node(node: Any) -> Any:
    # Reuse existing stable expression serialization for safe deep cloning.
    from .expression import expression_from_dict, expression_to_dict

    return expression_from_dict(expression_to_dict(node))


def apply_rewrite_rule_once(node: Any, rule_id: str) -> dict[str, Any]:
    if rule_id not in _RULE_IDS:
        raise ValueError("REWRITE_RULE_UNKNOWN")

    rule = _get_rule(rule_id)
    before = expression_to_string(node)

    replacement = _apply_rule(node, rule_id)
    if replacement is None:
        return {
            "changed": False,
            "result_node": node,
            "rule_id": rule.rule_id,
            "rule_version": rule.version,
            "trace": [
                {
                    "step": "apply_rewrite_rule_once",
                    "status": "no_match",
                    "rule_id": rule.rule_id,
                    "version": rule.version,
                    "rule_version": rule.version,
                    "before": before,
                    "after": before,
                }
            ],
        }

    after = expression_to_string(replacement)
    return {
        "changed": True,
        "result_node": replacement,
        "rule_id": rule.rule_id,
        "rule_version": rule.version,
        "trace": [
                {
                    "step": "apply_rewrite_rule_once",
                    "status": "matched",
                    "rule_id": rule.rule_id,
                    "version": rule.version,
                    "rule_version": rule.version,
                    "before": before,
                    "after": after,
                }
        ],
    }


def apply_first_matching_rule_once(node: Any) -> dict[str, Any]:
    checked: list[str] = []
    for rule in RULES_IN_ORDER:
        checked.append(rule.rule_id)
        result = apply_rewrite_rule_once(node, rule.rule_id)
        if result["changed"]:
            trace = list(result["trace"])
            trace.append(
                {
                    "step": "apply_first_matching_rule_once",
                    "status": "matched",
                    "applied_rule": result["rule_id"],
                    "checked_rules": checked,
                }
            )
            return {
                "changed": True,
                "result_node": result["result_node"],
                "applied_rule": result["rule_id"],
                "rule_version": result["rule_version"],
                "trace": trace,
            }

    return {
        "changed": False,
        "result_node": node,
        "applied_rule": None,
        "rule_version": None,
        "trace": [
            {
                "step": "apply_first_matching_rule_once",
                "status": "no_match",
                "checked_rules": checked,
            }
        ],
    }


def analyze_rewrite_once(expression_text: Any) -> dict[str, Any]:
    parsed = analyze_expression(expression_text)
    parse_trace = parsed.get("trace") if isinstance(parsed.get("trace"), list) else []
    component_versions = _rewrite_component_versions()

    expression_versions = parsed.get("component_versions")
    if isinstance(expression_versions, list):
        component_versions = _merge_versions(component_versions, expression_versions)

    if parsed.get("status") != "parsed":
        return {
            "status": "invalid_input",
            "input": expression_text,
            "before": None,
            "after": None,
            "applied_rule": None,
            "rule_version": None,
            "component_versions": component_versions,
            "trace": parse_trace
            + [
                {
                    "step": "rewrite",
                    "status": "skipped",
                    "reason": "PARSE_FAILED",
                }
            ],
        }

    expression_dict = parsed.get("expression")
    node = expression_from_dict(expression_dict)
    before = expression_to_string(node)

    rewrite_result = apply_first_matching_rule_once(node)
    after = expression_to_string(rewrite_result["result_node"])

    status = "rewritten" if rewrite_result["changed"] else "unchanged"

    if rewrite_result["changed"] and isinstance(rewrite_result.get("applied_rule"), str):
        for item in get_core_component_versions():
            if item.get("component_id") == rewrite_result["applied_rule"]:
                component_versions = _merge_versions(component_versions, [item])
                break

    return {
        "status": status,
        "input": expression_text,
        "before": before,
        "after": after,
        "applied_rule": rewrite_result.get("applied_rule"),
        "rule_version": rewrite_result.get("rule_version"),
        "component_versions": component_versions,
        "trace": parse_trace + list(rewrite_result.get("trace") or []),
    }


def rewrite_one_pass(node: Any) -> dict[str, Any]:
    before = expression_to_string(node)
    applied_rules: list[dict[str, str]] = []
    trace: list[dict[str, Any]] = []

    def _walk(current: Any) -> tuple[Any, bool]:
        changed_here = False
        working = current

        if isinstance(current, ExpressionNode) and current.node_type in _BINARY_NODE_TYPES:
            left_new, left_changed = _walk(current.left)
            right_new, right_changed = _walk(current.right)
            if left_changed or right_changed:
                working = ExpressionNode(node_type=current.node_type, left=left_new, right=right_new)
                changed_here = True

        node_result = apply_first_matching_rule_once(working)
        if node_result["changed"]:
            changed_here = True
            working = node_result["result_node"]

            applied_rule = node_result.get("applied_rule")
            rule_version = node_result.get("rule_version")
            if isinstance(applied_rule, str) and isinstance(rule_version, str):
                applied_rules.append({"rule_id": applied_rule, "version": rule_version})

            for step in node_result.get("trace", []):
                if not isinstance(step, dict):
                    continue
                if step.get("status") == "matched":
                    trace.append(step)

        return working, changed_here

    result_node, changed = _walk(node)
    after = expression_to_string(result_node)
    status = "rewritten" if changed else "unchanged"

    component_versions = _rewrite_component_versions(include_one_pass=True)
    for applied in applied_rules:
        for item in get_core_component_versions():
            if item.get("component_id") == applied["rule_id"] and item.get("version") == applied["version"]:
                component_versions = _merge_versions(component_versions, [item])
                break

    return {
        "status": status,
        "changed": changed,
        "result_node": result_node,
        "before": before,
        "after": after,
        "applied_rules": applied_rules,
        "component_versions": component_versions,
        "trace": trace,
    }


def analyze_rewrite_one_pass(expression_text: Any) -> dict[str, Any]:
    parsed = analyze_expression(expression_text)
    parse_trace = parsed.get("trace") if isinstance(parsed.get("trace"), list) else []
    component_versions = _rewrite_component_versions(include_one_pass=True)

    expression_versions = parsed.get("component_versions")
    if isinstance(expression_versions, list):
        component_versions = _merge_versions(component_versions, expression_versions)

    if parsed.get("status") != "parsed":
        return {
            "status": "invalid_input",
            "input": expression_text,
            "before": None,
            "after": None,
            "changed": False,
            "applied_rules": [],
            "component_versions": component_versions,
            "trace": parse_trace
            + [
                {
                    "step": "rewrite_one_pass",
                    "status": "skipped",
                    "reason": "PARSE_FAILED",
                }
            ],
        }

    expression_dict = parsed.get("expression")
    node = expression_from_dict(expression_dict)
    pass_result = rewrite_one_pass(node)
    component_versions = _merge_versions(component_versions, pass_result.get("component_versions", []))

    return {
        "status": pass_result["status"],
        "input": expression_text,
        "before": pass_result["before"],
        "after": pass_result["after"],
        "changed": pass_result["changed"],
        "applied_rules": pass_result["applied_rules"],
        "component_versions": component_versions,
        "trace": parse_trace + list(pass_result.get("trace") or []),
    }


def rewrite_n_passes(node: Any, max_passes: Any = DEFAULT_REWRITE_MAX_PASSES) -> dict[str, Any]:
    component_versions = _rewrite_component_versions(include_one_pass=True, include_n_passes=True)
    before = expression_to_string(node)
    passes_value, limit_error = _parse_max_passes(max_passes)
    if limit_error is not None:
        return {
            "status": "invalid_limit",
            "changed": False,
            "result_node": node,
            "before": before,
            "after": before,
            "max_passes": max_passes,
            "passes_executed": 0,
            "stopped_reason": "invalid_limit",
            "applied_rules": [],
            "component_versions": component_versions,
            "trace": [limit_error],
        }

    if passes_value == 0:
        return {
            "status": "unchanged",
            "changed": False,
            "result_node": node,
            "before": before,
            "after": before,
            "max_passes": 0,
            "passes_executed": 0,
            "stopped_reason": "max_passes_zero",
            "applied_rules": [],
            "component_versions": component_versions,
            "trace": [
                {
                    "step": "rewrite_n_passes",
                    "status": "unchanged",
                    "reason": "MAX_PASSES_ZERO",
                }
            ],
        }

    working = node
    changed_any = False
    applied_rules: list[dict[str, Any]] = []
    trace: list[dict[str, Any]] = []
    stopped_reason = "max_passes_reached"
    passes_executed = 0

    for pass_index in range(1, passes_value + 1):
        pass_result = rewrite_one_pass(working)
        passes_executed = pass_index
        if not pass_result["changed"]:
            stopped_reason = "no_change"
            trace.append(
                {
                    "step": "rewrite_n_passes",
                    "status": "stopped_no_change",
                    "pass_index": pass_index,
                }
            )
            break

        changed_any = True
        working = pass_result["result_node"]
        for item in pass_result.get("applied_rules", []):
            if not isinstance(item, dict):
                continue
            rule_id = item.get("rule_id")
            version = item.get("version")
            if not isinstance(rule_id, str) or not isinstance(version, str):
                continue
            applied_rules.append(
                {
                    "pass_index": pass_index,
                    "rule_id": rule_id,
                    "version": version,
                }
            )
            for version_item in get_core_component_versions():
                if version_item.get("component_id") == rule_id and version_item.get("version") == version:
                    component_versions = _merge_versions(component_versions, [version_item])
                    break

        for step in pass_result.get("trace", []):
            if not isinstance(step, dict):
                continue
            if step.get("step") == "apply_rewrite_rule_once" and step.get("status") == "matched":
                enriched = dict(step)
                enriched["pass_index"] = pass_index
                trace.append(enriched)

    result_node = working
    after = expression_to_string(result_node)
    status = "rewritten" if changed_any else "unchanged"

    return {
        "status": status,
        "changed": changed_any,
        "result_node": result_node,
        "before": before,
        "after": after,
        "max_passes": passes_value,
        "passes_executed": passes_executed,
        "stopped_reason": stopped_reason,
        "applied_rules": applied_rules,
        "component_versions": component_versions,
        "trace": trace,
    }


def analyze_rewrite_n_passes(expression_text: Any, max_passes: Any = DEFAULT_REWRITE_MAX_PASSES) -> dict[str, Any]:
    parsed = analyze_expression(expression_text)
    parse_trace = parsed.get("trace") if isinstance(parsed.get("trace"), list) else []
    component_versions = _rewrite_component_versions(include_one_pass=True, include_n_passes=True)

    expression_versions = parsed.get("component_versions")
    if isinstance(expression_versions, list):
        component_versions = _merge_versions(component_versions, expression_versions)

    if parsed.get("status") != "parsed":
        return {
            "status": "invalid_input",
            "input": expression_text,
            "before": None,
            "after": None,
            "changed": False,
            "max_passes": max_passes,
            "passes_executed": 0,
            "stopped_reason": "invalid_input",
            "applied_rules": [],
            "component_versions": component_versions,
            "trace": parse_trace
            + [
                {
                    "step": "rewrite_n_passes",
                    "status": "skipped",
                    "reason": "PARSE_FAILED",
                }
            ],
        }

    expression_dict = parsed.get("expression")
    node = expression_from_dict(expression_dict)
    rewrite_result = rewrite_n_passes(node, max_passes=max_passes)
    component_versions = _merge_versions(component_versions, rewrite_result.get("component_versions", []))

    return {
        "status": rewrite_result["status"],
        "input": expression_text,
        "before": rewrite_result["before"],
        "after": rewrite_result["after"],
        "changed": rewrite_result["changed"],
        "max_passes": rewrite_result["max_passes"],
        "passes_executed": rewrite_result["passes_executed"],
        "stopped_reason": rewrite_result["stopped_reason"],
        "applied_rules": rewrite_result["applied_rules"],
        "component_versions": component_versions,
        "trace": parse_trace + list(rewrite_result.get("trace") or []),
    }


def _apply_rule(node: Any, rule_id: str) -> Any | None:
    node_type = getattr(node, "node_type", None)
    left = getattr(node, "left", None)
    right = getattr(node, "right", None)

    if rule_id == "additive_identity_right" and node_type == "add" and is_zero(right):
        return clone_node(left)
    if rule_id == "additive_identity_left" and node_type == "add" and is_zero(left):
        return clone_node(right)
    if rule_id == "multiplicative_identity_right" and node_type == "mul" and is_one(right):
        return clone_node(left)
    if rule_id == "multiplicative_identity_left" and node_type == "mul" and is_one(left):
        return clone_node(right)
    if rule_id == "multiplicative_zero_right" and node_type == "mul" and is_zero(right):
        return clone_node(right)
    if rule_id == "multiplicative_zero_left" and node_type == "mul" and is_zero(left):
        return clone_node(left)
    return None


def _rewrite_component_versions(*, include_one_pass: bool = False, include_n_passes: bool = False) -> list[dict[str, str]]:
    selected: list[dict[str, str]] = []
    allowed = {"rewrite_rules_mvp"}
    if include_one_pass:
        allowed.add("rewrite_one_pass_mvp")
    if include_n_passes:
        allowed.add("rewrite_n_passes_mvp")
    for item in get_core_component_versions():
        component_id = item.get("component_id")
        if component_id in allowed:
            selected.append(item)
    return selected


def _merge_versions(base: list[dict[str, str]], incoming: list[dict[str, str]]) -> list[dict[str, str]]:
    merged: list[dict[str, str]] = []
    seen: set[tuple[str, str]] = set()
    for item in [*base, *incoming]:
        if not isinstance(item, dict):
            continue
        component_id = str(item.get("component_id") or "")
        version = str(item.get("version") or "")
        if not component_id or not version:
            continue
        key = (component_id, version)
        if key in seen:
            continue
        seen.add(key)
        merged.append(item)
    return merged


def _get_rule(rule_id: str) -> RewriteRule:
    for rule in RULES_IN_ORDER:
        if rule.rule_id == rule_id:
            return rule
    raise ValueError("REWRITE_RULE_UNKNOWN")


def _parse_max_passes(value: Any) -> tuple[int, dict[str, Any] | None]:
    if isinstance(value, bool) or not isinstance(value, int):
        return 0, {
            "step": "rewrite_n_passes_limit",
            "status": "error",
            "reason": "MAX_PASSES_TYPE_INVALID",
            "hard_max_passes": HARD_MAX_REWRITE_PASSES,
        }
    if value < 0:
        return 0, {
            "step": "rewrite_n_passes_limit",
            "status": "error",
            "reason": "MAX_PASSES_NEGATIVE",
            "hard_max_passes": HARD_MAX_REWRITE_PASSES,
        }
    if value > HARD_MAX_REWRITE_PASSES:
        return 0, {
            "step": "rewrite_n_passes_limit",
            "status": "error",
            "reason": "MAX_PASSES_EXCEEDS_HARD_MAX",
            "hard_max_passes": HARD_MAX_REWRITE_PASSES,
        }
    return value, None
