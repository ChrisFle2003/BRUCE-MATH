from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from ..trace_schema import safe_shutdown_trace


def invalid_request(
    errors: list[str],
    *,
    pipeline: str = "mcp_adapter",
    user_input: Any = "missing",
) -> dict[str, Any]:
    message = "; ".join(errors) if errors else "Invalid request."
    trace = safe_shutdown_trace(
        pipeline=pipeline,
        mode=pipeline,
        user_input=user_input,
        normalized_input="missing",
        failed_at="payload_validation",
        reason="MCP_INVALID_REQUEST",
        message=message,
        output=None,
        extra={"validation_errors": errors},
    )
    return {
        "status": "invalid_request",
        "errors": errors,
        "result_text": None,
        "result": None,
        "trace_id": trace["trace_id"],
        "trace": trace,
    }


def trace_root(repo_root: Path | None, requested_trace_root: Path | None) -> Path:
    if requested_trace_root is not None:
        return requested_trace_root
    root = repo_root or Path(__file__).resolve().parent.parent.parent
    return root / "traces"


def lookup_trace_inside_root(trace_id: str, trace_root: Path) -> dict[str, Any] | None:
    root = trace_root.resolve()
    index_path = root / "index.jsonl"
    if index_path.exists():
        for line in reversed(index_path.read_text(encoding="utf-8").splitlines()):
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                continue
            if record.get("trace_id") != trace_id:
                continue
            trace = load_indexed_trace_path(str(record.get("path", "")), root)
            if trace and trace.get("trace_id") == trace_id:
                return trace

    for candidate in sorted(root.glob(f"**/{trace_id}*.json"), reverse=True):
        trace = load_trace_if_inside_root(candidate, root)
        if trace and trace.get("trace_id") == trace_id:
            return trace
    return None


def sanitize_trace_record(record: dict[str, Any], trace_root: Path) -> dict[str, Any]:
    sanitized = dict(record)
    path = sanitized.get("path")
    if isinstance(path, str) and path:
        try:
            resolved = Path(path).resolve()
            root = trace_root.resolve()
            if not is_relative_to(resolved, root):
                sanitized["path"] = None
        except OSError:
            sanitized["path"] = None
    return sanitized


def load_trace_if_inside_root(path: Path, root: Path) -> dict[str, Any] | None:
    try:
        resolved = path.resolve()
    except OSError:
        return None
    if not is_relative_to(resolved, root):
        return None
    if not resolved.exists():
        return None
    try:
        with resolved.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, json.JSONDecodeError):
        return None
    return data if isinstance(data, dict) else None


def load_indexed_trace_path(raw_path: str, root: Path) -> dict[str, Any] | None:
    if not raw_path:
        return None
    path = Path(raw_path)
    candidates = [path] if path.is_absolute() else [path, root / path]
    for candidate in candidates:
        trace = load_trace_if_inside_root(candidate, root)
        if trace is not None:
            return trace
    return None


def is_relative_to(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
    except ValueError:
        return False
    return True


__all__ = [
    "invalid_request",
    "lookup_trace_inside_root",
    "sanitize_trace_record",
    "trace_root",
]
