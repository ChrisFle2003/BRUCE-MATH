from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .calculator import extract_operation_and_slots


def load_json(path: Path) -> dict[str, Any] | None:
    if not path.exists():
        return None
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def module_priority(module: dict[str, Any]) -> int:
    value = module.get("priority", 0)
    try:
        return int(value)
    except Exception:
        return 0


def iter_module_candidates(repo_root: Path) -> list[tuple[Path, dict[str, Any]]]:
    candidates: list[tuple[Path, dict[str, Any]]] = []
    for path in repo_root.glob("modules/**/*.json"):
        data = load_json(path)
        if data is None:
            continue
        if not all(key in data for key in ("id", "version", "subject", "patterns", "status")):
            continue
        candidates.append((path, data))
    return candidates


def resolve_module(repo_root: Path, text: str, operation: str) -> dict[str, Any] | None:
    matches: list[dict[str, Any]] = []
    for path, data in iter_module_candidates(repo_root):
        if data.get("status") != "active":
            continue
        if data.get("subject") != "math":
            continue
        if data.get("operation") != operation:
            continue
        if operation == "expression_eval":
            data["_source_path"] = str(path)
            matches.append(data)
            continue

        lower_input = text.lower()
        patterns = [str(p).lower() for p in data.get("patterns", [])]
        if any(pattern in lower_input for pattern in patterns) or extract_operation_and_slots(text) is not None:
            data["_source_path"] = str(path)
            matches.append(data)

    if not matches:
        return None

    matches.sort(
        key=lambda item: (
            -module_priority(item),
            str(item.get("id", "")),
            str(item.get("version", "")),
            str(item.get("_source_path", "")),
        )
    )
    chosen = dict(matches[0])
    chosen.pop("_source_path", None)
    return chosen


def resolve_formula(repo_root: Path, formula_id: str | None, formula_version: str | None) -> dict[str, Any] | None:
    for formula_file in repo_root.glob("modules/**/formulas/*.json"):
        formula = load_json(formula_file)
        if formula is None:
            continue
        if formula.get("formula_id") != formula_id:
            continue
        if formula.get("version") != formula_version:
            continue
        if formula.get("status") != "active":
            continue
        return formula
    return None


def resolve_template(repo_root: Path, template_id: str | None) -> dict[str, Any] | None:
    for template_file in repo_root.glob("modules/**/templates/*.json"):
        template = load_json(template_file)
        if template is None:
            continue
        if template.get("template_id") != template_id:
            continue
        if template.get("status") != "active":
            continue
        return template
    return None


def select_template_id(module: dict[str, Any], language: str) -> str | None:
    template_by_language = module.get("template_id_by_language")
    if isinstance(template_by_language, dict):
        selected = template_by_language.get(language)
        if selected:
            return str(selected)
    template_id = module.get("template_id")
    if template_id is None:
        return None
    return str(template_id)
