from __future__ import annotations

from typing import Any

from .rewrite_rules import (
    DEFAULT_REWRITE_MAX_PASSES,
    HARD_MAX_REWRITE_PASSES,
    analyze_rewrite_n_passes,
)
from .trace_schema import build_trace_meta
from .versioning import get_core_component_versions


DEFAULT_SIMPLIFIER_MAX_PASSES = DEFAULT_REWRITE_MAX_PASSES
HARD_SIMPLIFIER_MAX_PASSES = HARD_MAX_REWRITE_PASSES
SIMPLIFIER_PROFILE_ID = "algebra_simplifier_mvp"
SIMPLIFIER_PROFILE_VERSION = "v1"
SIMPLIFIER_PROFILE_NAME = "algebra_simplifier_mvp_v1"


def simplify_expression(expression_text: Any, max_passes: Any = DEFAULT_SIMPLIFIER_MAX_PASSES) -> dict[str, Any]:
    rewrite_result = analyze_rewrite_n_passes(expression_text, max_passes=max_passes)
    component_versions = _merge_versions(
        _simplifier_component_versions(),
        rewrite_result.get("component_versions", []),
    )
    trace = [
        {
            "step": "algebra_simplifier",
            "status": "started",
            "profile": SIMPLIFIER_PROFILE_NAME,
            "component_id": SIMPLIFIER_PROFILE_ID,
            "version": SIMPLIFIER_PROFILE_VERSION,
            "max_passes": max_passes,
        }
    ]
    trace.extend(list(rewrite_result.get("trace") or []))

    status = _simplifier_status(rewrite_result.get("status"))
    trace_meta = build_trace_meta(
        pipeline="algebra_simplifier",
        mode="simplify",
        status="success" if status in {"simplified", "unchanged"} else "safe_shutdown",
        user_input=expression_text,
        normalized_input=rewrite_result.get("before") or "missing",
        steps=trace,
        output=rewrite_result.get("after"),
        result=rewrite_result.get("after"),
        verification={
            "status": "bounded_rewrite_complete"
            if status in {"simplified", "unchanged"}
            else "not_reached"
        },
        failed_at=None if status in {"simplified", "unchanged"} else "rewrite_validation",
        safe_shutdown_reason=None if status in {"simplified", "unchanged"} else str(rewrite_result.get("stopped_reason")),
        error_code=None if status in {"simplified", "unchanged"} else str(rewrite_result.get("stopped_reason") or "SIMPLIFIER_INVALID_INPUT"),
        error_message=None if status in {"simplified", "unchanged"} else str(rewrite_result.get("stopped_reason") or "Simplifier input invalid."),
        claim_scope="bounded_rewrite_profile_only",
        extra={
            "component_id": SIMPLIFIER_PROFILE_ID,
            "component_version": SIMPLIFIER_PROFILE_VERSION,
            "component_versions": component_versions,
            "applied_rules": _canonical_applied_rules(rewrite_result.get("applied_rules") or []),
            "stopped_reason": rewrite_result.get("stopped_reason"),
        },
    )

    return {
        "status": status,
        "input": rewrite_result.get("input", expression_text),
        "before": rewrite_result.get("before"),
        "after": rewrite_result.get("after"),
        "changed": bool(rewrite_result.get("changed")),
        "max_passes": rewrite_result.get("max_passes", max_passes),
        "passes_executed": rewrite_result.get("passes_executed", 0),
        "stopped_reason": rewrite_result.get("stopped_reason"),
        "applied_rules": list(rewrite_result.get("applied_rules") or []),
        "component_versions": component_versions,
        "trace": trace,
        "legacy_trace": trace,
        "trace_meta": trace_meta,
        "canonical_trace": trace_meta,
    }


def _simplifier_status(rewrite_status: Any) -> str:
    if rewrite_status == "rewritten":
        return "simplified"
    if rewrite_status == "unchanged":
        return "unchanged"
    if rewrite_status in {"invalid_input", "parse_failed"}:
        return "invalid_input"
    if rewrite_status == "invalid_limit":
        return "invalid_limit"
    return "invalid_input"


def _simplifier_component_versions() -> list[dict[str, str]]:
    return [
        item
        for item in get_core_component_versions()
        if item.get("component_id") == SIMPLIFIER_PROFILE_ID and item.get("version") == SIMPLIFIER_PROFILE_VERSION
    ]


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


def _canonical_applied_rules(items: list[Any]) -> list[dict[str, Any]]:
    canonical: list[dict[str, Any]] = []
    for item in items:
        if not isinstance(item, dict):
            continue
        copied = dict(item)
        if "rule_version" not in copied and "version" in copied:
            copied["rule_version"] = copied["version"]
        canonical.append(copied)
    return canonical
