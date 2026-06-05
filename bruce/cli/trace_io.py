from __future__ import annotations

from pathlib import Path
from typing import Any

from ..core import BruceCore


def persist_result_trace(
    *,
    result: dict[str, Any],
    core: BruceCore,
    trace_root: Path,
) -> Path | None:
    trace = result.get("trace")
    if not isinstance(trace, dict):
        trace = result.get("trace_meta")
    if not isinstance(trace, dict):
        return None

    persisted_path = core.persist_trace_append_only(trace, trace_root=trace_root)
    result["persisted_trace_path"] = str(persisted_path)
    return persisted_path
