from __future__ import annotations

from typing import Any

from .trace_logger import build_canonical_trace


TraceDict = dict[str, Any]


def verification_trace(status: str, **extra: Any) -> TraceDict:
    payload: TraceDict = {"status": status}
    payload.update(extra)
    return payload


def mode_trace(
    *,
    pipeline: str,
    mode: str,
    status: str,
    user_input: Any,
    normalized_input: Any,
    steps: list[dict[str, Any]] | None = None,
    output: Any = None,
    result: Any = None,
    verification: TraceDict | None = None,
    failed_at: str | None = None,
    safe_shutdown_reason: str | None = None,
    error_code: str | None = None,
    error_message: str | None = None,
    claim_scope: str,
    extra: TraceDict | None = None,
) -> TraceDict:
    return build_canonical_trace(
        pipeline=pipeline,
        mode=mode,
        status=status,
        user_input=user_input,
        normalized_input=normalized_input,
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
    extra: TraceDict | None = None,
) -> TraceDict:
    return mode_trace(
        pipeline=pipeline,
        mode=mode or pipeline,
        status=status,
        user_input=user_input,
        normalized_input=normalized_input,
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


def successful_trace(
    *,
    pipeline: str,
    mode: str,
    user_input: Any,
    normalized_input: Any,
    result: Any,
    output: Any,
    verification_status: str,
    claim_scope: str,
    steps: list[dict[str, Any]] | None = None,
    extra: TraceDict | None = None,
) -> TraceDict:
    return mode_trace(
        pipeline=pipeline,
        mode=mode,
        status="success",
        user_input=user_input,
        normalized_input=normalized_input,
        steps=steps,
        output=output,
        result=result,
        verification=verification_trace(verification_status),
        claim_scope=claim_scope,
        extra=extra,
    )


def safe_shutdown_trace(
    *,
    pipeline: str,
    mode: str,
    user_input: Any,
    normalized_input: Any,
    failed_at: str,
    reason: str,
    message: str,
    steps: list[dict[str, Any]] | None = None,
    output: Any = None,
    extra: TraceDict | None = None,
) -> TraceDict:
    return mode_trace(
        pipeline=pipeline,
        mode=mode,
        status="safe_shutdown",
        user_input=user_input,
        normalized_input=normalized_input,
        steps=steps,
        output=output,
        result=None,
        verification=verification_trace("not_reached"),
        failed_at=failed_at,
        safe_shutdown_reason=reason,
        error_code=reason,
        error_message=message,
        claim_scope="no_claim_safe_shutdown",
        extra=extra,
    )


def error_trace(
    *,
    pipeline: str,
    mode: str,
    user_input: Any,
    normalized_input: Any,
    failed_at: str,
    error_code: str,
    error_message: str,
    steps: list[dict[str, Any]] | None = None,
    extra: TraceDict | None = None,
) -> TraceDict:
    return safe_shutdown_trace(
        pipeline=pipeline,
        mode=mode,
        user_input=user_input,
        normalized_input=normalized_input,
        failed_at=failed_at,
        reason=error_code,
        message=error_message,
        steps=steps,
        extra=extra,
    )
