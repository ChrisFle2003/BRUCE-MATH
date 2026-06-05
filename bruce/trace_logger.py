from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any
from uuid import uuid4

TRACE_SCHEMA_VERSION = "1.1.0"


def generate_trace_id() -> str:
    now = datetime.now().astimezone()
    suffix = uuid4().hex[:6]
    return f"TRACE-{now.strftime('%Y%m%d%H%M%S%f')}-{suffix}"


def build_base_trace(user_input: str) -> dict[str, Any]:
    return {
        "trace_id": generate_trace_id(),
        "timestamp": datetime.now().astimezone().isoformat(timespec="seconds"),
        "trace_schema_version": TRACE_SCHEMA_VERSION,
        "input": user_input,
        "normalized_input": "",
        "pipeline": "core",
        "mode": "core",
        "language": {"detected": "unknown", "confidence": 0.0},
        "subject": {"detected": "unknown", "confidence": 0.0},
        "intent": {"detected": "unknown", "confidence": 0.0},
        "language_code": "unknown",
        "subject_code": "unknown",
        "intent_code": "unknown",
        "module_id": None,
        "template_id": None,
        "formula_id": None,
        "raw_slots": {},
        "slots": {},
        "result": None,
        "verification": {"status": "not_reached"},
        "status": "processing",
        "failed_at": None,
        "safe_shutdown_reason": None,
        "error": None,
        "claim_scope": "missing",
    }


def build_canonical_trace(
    *,
    pipeline: str,
    status: str,
    user_input: Any = "not_applicable",
    normalized_input: Any = "not_applicable",
    mode: str | None = None,
    steps: list[dict[str, Any]] | None = None,
    output: Any = "not_applicable",
    result: Any = "not_applicable",
    verification: Any = None,
    failed_at: str | None = None,
    safe_shutdown_reason: str | None = None,
    error_code: str | None = None,
    error_message: str | None = None,
    claim_scope: str = "not_applicable",
    extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    trace: dict[str, Any] = {
        "trace_id": generate_trace_id(),
        "timestamp": datetime.now().astimezone().isoformat(timespec="seconds"),
        "trace_schema_version": TRACE_SCHEMA_VERSION,
        "input": user_input,
        "normalized_input": normalized_input,
        "pipeline": pipeline,
        "mode": mode or pipeline,
        "status": status,
        "failed_at": failed_at,
        "safe_shutdown_reason": safe_shutdown_reason,
        "error": None,
        "output": output,
        "result": result,
        "verification": verification if verification is not None else {"status": "not_applicable"},
        "claim_scope": claim_scope,
        "steps": list(steps or []),
    }
    if error_code or error_message:
        trace["error"] = {
            "code": error_code or "UNKNOWN_ERROR",
            "message": error_message or error_code or "Unknown error",
        }
    if extra:
        trace.update(extra)
    return trace


def build_trace_meta(
    *,
    pipeline: str,
    status: str,
    user_input: Any = "not_applicable",
    normalized_input: Any = "not_applicable",
    mode: str | None = None,
    steps: list[dict[str, Any]] | None = None,
    output: Any = "not_applicable",
    result: Any = "not_applicable",
    verification: Any = None,
    failed_at: str | None = None,
    safe_shutdown_reason: str | None = None,
    error_code: str | None = None,
    error_message: str | None = None,
    claim_scope: str = "not_applicable",
    extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    return build_canonical_trace(
        pipeline=pipeline,
        status=status,
        user_input=user_input,
        normalized_input=normalized_input,
        mode=mode,
        steps=steps,
        output=output,
        result=result,
        verification=verification,
        failed_at=failed_at,
        safe_shutdown_reason=safe_shutdown_reason,
        error_code=error_code,
        error_message=error_message,
        claim_scope=claim_scope,
        extra=extra,
    )


def load_json(path: Path) -> dict[str, Any] | None:
    if not path.exists():
        return None
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def append_trace_index(trace_root: Path, trace: dict[str, Any], trace_path: Path) -> None:
    index_path = trace_root / "index.jsonl"
    record = {
        "trace_id": trace.get("trace_id"),
        "timestamp": trace.get("timestamp"),
        "status": trace.get("status"),
        "module_id": (trace.get("module") or {}).get("id"),
        "path": str(trace_path),
    }
    with index_path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False))
        handle.write("\n")


def persist_trace_append_only(trace: dict[str, Any], trace_root: Path) -> Path:
    timestamp = trace.get("timestamp") or datetime.now().astimezone().isoformat(timespec="seconds")
    dt = datetime.fromisoformat(timestamp)
    day_dir = trace_root / f"{dt.year:04d}" / f"{dt.month:02d}" / f"{dt.day:02d}"
    day_dir.mkdir(parents=True, exist_ok=True)

    base_name = str(trace.get("trace_id", generate_trace_id()))
    suffix = 1
    payload = json.dumps(trace, ensure_ascii=False, indent=2)

    while True:
        if suffix == 1:
            candidate = day_dir / f"{base_name}.json"
        else:
            candidate = day_dir / f"{base_name}-{suffix - 1}.json"
        try:
            with candidate.open("x", encoding="utf-8") as handle:
                handle.write(payload)
            append_trace_index(trace_root, trace, candidate)
            return candidate
        except FileExistsError:
            suffix += 1


def lookup_trace_by_id(trace_id: str, trace_root: Path, repo_root: Path) -> dict[str, Any] | None:
    index_path = trace_root / "index.jsonl"

    if index_path.exists():
        lines = index_path.read_text(encoding="utf-8").splitlines()
        for line in reversed(lines):
            line = line.strip()
            if not line:
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                continue
            if record.get("trace_id") != trace_id:
                continue

            trace_path = Path(str(record.get("path", "")))
            if not trace_path.is_absolute():
                trace_path = repo_root / trace_path
            trace = load_json(trace_path)
            if trace and trace.get("trace_id") == trace_id:
                return trace

    candidates = sorted(trace_root.glob(f"**/{trace_id}*.json"))
    for candidate in reversed(candidates):
        trace = load_json(candidate)
        if trace and trace.get("trace_id") == trace_id:
            return trace
    return None


def list_trace_records(
    trace_root: Path,
    repo_root: Path,
    status: str | None = None,
    day: str | None = None,
    module_id: str | None = None,
    limit: int = 20,
) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    index_path = trace_root / "index.jsonl"

    if index_path.exists():
        lines = index_path.read_text(encoding="utf-8").splitlines()
        for line in reversed(lines):
            line = line.strip()
            if not line:
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                continue
            if status and record.get("status") != status:
                continue
            if module_id and record.get("module_id") != module_id:
                continue
            timestamp = str(record.get("timestamp", ""))
            if day and not timestamp.startswith(day):
                continue
            records.append(record)
            if len(records) >= limit:
                return records

    if len(records) < limit:
        existing_paths = {str(r.get("path", "")) for r in records}
        for candidate in sorted(trace_root.glob("**/*.json"), reverse=True):
            if candidate.name == "index.jsonl":
                continue
            rel_path = str(candidate)
            if rel_path in existing_paths:
                continue
            trace = load_json(candidate)
            if trace is None:
                continue
            record = {
                "trace_id": trace.get("trace_id"),
                "timestamp": trace.get("timestamp"),
                "status": trace.get("status"),
                "module_id": (trace.get("module") or {}).get("id"),
                "path": rel_path,
            }
            if status and record.get("status") != status:
                continue
            if module_id and record.get("module_id") != module_id:
                continue
            timestamp = str(record.get("timestamp", ""))
            if day and not timestamp.startswith(day):
                continue
            records.append(record)
            if len(records) >= limit:
                break

    return records
