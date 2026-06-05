from __future__ import annotations

from pathlib import Path
from typing import Any

from .trace_logger import (
    list_trace_records,
    lookup_trace_by_id,
    persist_trace_append_only,
)


def persist_trace(trace: dict[str, Any], trace_root: Path) -> Path:
    return persist_trace_append_only(trace=trace, trace_root=trace_root)


def lookup_trace(trace_id: str, trace_root: Path, repo_root: Path) -> dict[str, Any] | None:
    return lookup_trace_by_id(trace_id=trace_id, trace_root=trace_root, repo_root=repo_root)


def list_traces(
    trace_root: Path,
    repo_root: Path,
    *,
    status: str | None = None,
    day: str | None = None,
    module_id: str | None = None,
    limit: int = 20,
) -> list[dict[str, Any]]:
    return list_trace_records(
        trace_root=trace_root,
        repo_root=repo_root,
        status=status,
        day=day,
        module_id=module_id,
        limit=limit,
    )
