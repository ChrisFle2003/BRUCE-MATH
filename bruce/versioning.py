from __future__ import annotations

from dataclasses import dataclass
from typing import Any


VERSION_CATEGORIES = {
    "formula",
    "rule",
    "parser",
    "template",
    "knowledge_module",
    "sequence_pattern",
    "expression_tree",
}


@dataclass(frozen=True)
class BruceComponentVersion:
    component_id: str
    version: str
    category: str
    description: str


def make_version_reference(
    component_id: str,
    version: str,
    category: str,
    description: str = "",
) -> BruceComponentVersion:
    component_id_norm = _normalize_required_text(component_id, "component_id")
    version_norm = _normalize_required_text(version, "version")
    if category not in VERSION_CATEGORIES:
        raise ValueError("VERSION_INVALID_CATEGORY")
    if not isinstance(description, str):
        raise ValueError("VERSION_INVALID_DESCRIPTION")
    return BruceComponentVersion(
        component_id=component_id_norm,
        version=version_norm,
        category=category,
        description=description.strip(),
    )


def version_reference_to_dict(ref: BruceComponentVersion) -> dict[str, str]:
    if not isinstance(ref, BruceComponentVersion):
        raise ValueError("VERSION_REFERENCE_REQUIRED")
    return {
        "component_id": ref.component_id,
        "version": ref.version,
        "category": ref.category,
        "description": ref.description,
    }


def version_reference_from_dict(data: Any) -> BruceComponentVersion:
    if not isinstance(data, dict):
        raise ValueError("VERSION_NOT_OBJECT")
    return make_version_reference(
        component_id=data.get("component_id"),
        version=data.get("version"),
        category=data.get("category"),
        description=data.get("description", ""),
    )


def get_core_component_versions() -> list[dict[str, str]]:
    refs = [
        make_version_reference(
            component_id="expression_tree_mvp",
            version="v1",
            category="expression_tree",
            description="Basic deterministic expression tree nodes.",
        ),
        make_version_reference(
            component_id="expression_parser_basic",
            version="v1",
            category="parser",
            description="Basic deterministic expression parser without parentheses.",
        ),
        make_version_reference(
            component_id="expression_parser_parentheses",
            version="v2",
            category="parser",
            description="Deterministic expression parser with simple parentheses support.",
        ),
        make_version_reference(
            component_id="sequence_pattern_v2",
            version="v2",
            category="sequence_pattern",
            description="Deterministic sequence pattern analysis V2.",
        ),
        make_version_reference(
            component_id="rewrite_rules_mvp",
            version="v1",
            category="rule",
            description="Deterministic rewrite-rules MVP bundle.",
        ),
        make_version_reference(
            component_id="rewrite_one_pass_mvp",
            version="v1",
            category="rule",
            description="Deterministic single traversal rewrite profile for expression trees.",
        ),
        make_version_reference(
            component_id="rewrite_n_passes_mvp",
            version="v1",
            category="rule",
            description="Deterministic bounded multi-pass rewrite profile for expression trees.",
        ),
        make_version_reference(
            component_id="algebra_simplifier_mvp",
            version="v1",
            category="knowledge_module",
            description="Deterministic algebra simplifier MVP using bounded rewrite_n_passes.",
        ),
        make_version_reference(
            component_id="mcp_repeated_addition_optimizer",
            version="v1",
            category="rule",
            description="MCP adapter repeated-addition optimization profile.",
        ),
        make_version_reference(
            component_id="repeated_addition_to_multiplication",
            version="v1",
            category="rule",
            description="a + a + ... + a -> n * a for repeated numeric addition.",
        ),
        make_version_reference(
            component_id="additive_identity_right",
            version="v1",
            category="rule",
            description="x + 0 -> x",
        ),
        make_version_reference(
            component_id="additive_identity_left",
            version="v1",
            category="rule",
            description="0 + x -> x",
        ),
        make_version_reference(
            component_id="multiplicative_identity_right",
            version="v1",
            category="rule",
            description="x * 1 -> x",
        ),
        make_version_reference(
            component_id="multiplicative_identity_left",
            version="v1",
            category="rule",
            description="1 * x -> x",
        ),
        make_version_reference(
            component_id="multiplicative_zero_right",
            version="v1",
            category="rule",
            description="x * 0 -> 0",
        ),
        make_version_reference(
            component_id="multiplicative_zero_left",
            version="v1",
            category="rule",
            description="0 * x -> 0",
        ),
    ]
    return [version_reference_to_dict(ref) for ref in refs]


def _normalize_required_text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"VERSION_INVALID_{field.upper()}")
    return value.strip()
