from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from fractions import Fraction
from math import gcd
from typing import Any

from .trace_logger import build_trace_meta
from .versioning import get_core_component_versions

SEQUENCE_PATTERN_ERROR_CODES = {
    "NOT_LIST": "SEQUENCE_NOT_LIST",
    "TOO_SHORT": "SEQUENCE_TOO_SHORT",
    "EMPTY": "SEQUENCE_EMPTY",
    "NON_NUMERIC": "SEQUENCE_NON_NUMERIC_VALUE",
    "INVALID_OPTIONS": "SEQUENCE_INVALID_OPTIONS",
    "TOO_LONG": "SEQUENCE_TOO_LONG",
    "NO_PATTERN_FOUND": "SEQUENCE_NO_PATTERN_FOUND",
    "PATTERN_LIMIT_REACHED": "SEQUENCE_PATTERN_LIMIT_REACHED",
}

CHECKED_PATTERN_CLASSES = [
    "constant_sequence",
    "arithmetic_sequence",
    "geometric_sequence",
    "constant_second_difference",
    "linear_formula",
    "quadratic_formula",
    "divisibility_pattern",
    "modulo_pattern",
]

DEFAULT_MAX_SEQUENCE_LENGTH = 100
DEFAULT_NEXT_VALUES = 3
DEFAULT_MAX_PATTERNS = 10

_PATTERN_PRIORITY = {
    "constant": 0,
    "arithmetic": 1,
    "geometric": 2,
    "quadratic": 3,
    "constant_second_difference": 4,
    "linear": 5,
}


@dataclass(frozen=True)
class PatternCandidate:
    pattern_type: str
    rule: str
    parameters: dict[str, Any]
    generative: bool


@dataclass(frozen=True)
class SequenceAnalysisResult:
    status: str
    pattern_type: str | None
    input_sequence: list[int | float]
    next_values: list[int | float]
    confidence: float
    formula: str | None
    component_versions: list[dict[str, str]]
    trace: list[dict[str, Any]]
    reason: str | None
    matched_patterns: list[dict[str, Any]]
    checked_pattern_classes: list[str]
    trace_meta: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        base = asdict(self)
        # Backward-compatible aliases used by existing code/tests.
        base["sequence"] = list(self.input_sequence)
        base["patterns"] = list(self.matched_patterns)
        base["trace"] = list(self.trace)
        base["legacy_trace"] = list(self.trace)
        base["canonical_trace"] = dict(self.trace_meta)
        return base


def analyze_sequence(sequence: Any, options: dict[str, Any] | None = None) -> dict[str, Any]:
    component_versions = _sequence_component_versions()
    trace: list[dict[str, Any]] = []
    trace.append(
        {
            "step": "component_version",
            "status": "ok",
            "component_id": "sequence_pattern_v2",
            "version": "v2",
        }
    )
    validation = _validate_sequence_input(sequence, options)
    if validation["status"] != "ok":
        reason = validation["reason"]
        trace.append({"step": "input_validation", "status": "error", "reason": reason})
        return SequenceAnalysisResult(
            status="invalid_input",
            pattern_type=None,
            input_sequence=[],
            next_values=[],
            confidence=0.0,
            formula=None,
            component_versions=component_versions,
            trace=trace,
            reason=reason,
            matched_patterns=[],
            checked_pattern_classes=list(CHECKED_PATTERN_CLASSES),
            trace_meta=_sequence_trace_meta(
                status="invalid_input",
                sequence=sequence,
                normalized_sequence=[],
                trace=trace,
                component_versions=component_versions,
                matched_patterns=[],
                reason=reason,
                failed_at="input_validation",
                error_code=reason,
                error_message=reason,
                next_values=[],
            ),
        ).to_dict()

    values: list[int | float] = validation["values"]
    options_parsed = validation["options"]
    next_count = options_parsed["next_values"]
    max_patterns = options_parsed["max_patterns"]
    values_f = [_to_fraction(v) for v in values]

    trace.append({"step": "parse_sequence", "status": "ok", "values": values})

    candidates: list[PatternCandidate] = []
    matched_patterns: list[dict[str, Any]] = []

    constant = _detect_constant(values_f)
    if constant is not None:
        candidates.append(constant)
        matched_patterns.append(_candidate_to_pattern(constant))
        trace.append({
            "step": "check_constant",
            "status": "matched",
            "value": _fraction_to_number(constant.parameters["value"]),
        })
    else:
        trace.append({"step": "check_constant", "status": "no_match"})

    arithmetic = _detect_arithmetic(values_f)
    if arithmetic is not None:
        candidates.append(arithmetic)
        matched_patterns.append(_candidate_to_pattern(arithmetic))
        trace.append({
            "step": "check_arithmetic",
            "status": "matched",
            "difference": _fraction_to_number(arithmetic.parameters["difference"]),
        })

        linear = _build_linear_candidate(values_f[0], arithmetic.parameters["difference"])
        candidates.append(linear)
        matched_patterns.append(_candidate_to_pattern(linear))
        trace.append({
            "step": "derive_linear_formula",
            "status": "matched",
            "formula": linear.rule,
        })
    else:
        trace.append({"step": "check_arithmetic", "status": "no_match"})

    geometric = _detect_geometric(values_f)
    if geometric is not None:
        candidates.append(geometric)
        matched_patterns.append(_candidate_to_pattern(geometric))
        trace.append({
            "step": "check_geometric",
            "status": "matched",
            "ratio": _fraction_to_number(geometric.parameters["ratio"]),
        })
    else:
        trace.append({"step": "check_geometric", "status": "no_match"})

    second_diff = _detect_constant_second_difference(values_f)
    if second_diff is not None:
        candidates.append(second_diff)
        matched_patterns.append(_candidate_to_pattern(second_diff))
        trace.append(
            {
                "step": "check_constant_second_difference",
                "status": "matched",
                "first_differences": [_fraction_to_number(v) for v in second_diff.parameters["first_differences"]],
                "second_differences": [_fraction_to_number(v) for v in second_diff.parameters["second_differences"]],
            }
        )

        quadratic = _build_quadratic_candidate(values_f)
        if quadratic is not None:
            candidates.append(quadratic)
            matched_patterns.append(_candidate_to_pattern(quadratic))
            trace.append(
                {
                    "step": "derive_quadratic_formula",
                    "status": "matched",
                    "formula": quadratic.rule,
                }
            )
        else:
            trace.append({"step": "derive_quadratic_formula", "status": "no_match"})
    else:
        trace.append({"step": "check_constant_second_difference", "status": "no_match"})

    divisibility = _detect_divisibility(values)
    if divisibility is not None:
        matched_patterns.append(divisibility)
        trace.append(
            {
                "step": "check_divisibility",
                "status": "matched",
                "divisor": divisibility["parameters"]["divisor"],
            }
        )
    else:
        trace.append({"step": "check_divisibility", "status": "no_match"})

    modulo = _detect_modulo(values)
    if modulo is not None:
        matched_patterns.append(modulo)
        trace.append(
            {
                "step": "check_modulo",
                "status": "matched",
                "modulus": modulo["parameters"]["modulus"],
                "remainder": modulo["parameters"]["remainder"],
            }
        )
    else:
        trace.append({"step": "check_modulo", "status": "no_match"})

    # Keep deterministic stable order and optional truncation for descriptive patterns list.
    matched_patterns = _sort_patterns(matched_patterns)
    if len(matched_patterns) > max_patterns:
        matched_patterns = matched_patterns[:max_patterns]
        trace.append(
            {
                "step": "pattern_limit",
                "status": "partial",
                "reason": SEQUENCE_PATTERN_ERROR_CODES["PATTERN_LIMIT_REACHED"],
            }
        )

    if not candidates:
        trace.append({"step": "final_decision", "status": "no_match"})
        return SequenceAnalysisResult(
            status="no_match",
            pattern_type=None,
            input_sequence=values,
            next_values=[],
            confidence=0.0,
            formula=None,
            component_versions=component_versions,
            trace=trace,
            reason=SEQUENCE_PATTERN_ERROR_CODES["NO_PATTERN_FOUND"],
            matched_patterns=matched_patterns,
            checked_pattern_classes=list(CHECKED_PATTERN_CLASSES),
            trace_meta=_sequence_trace_meta(
                status="no_match",
                sequence=sequence,
                normalized_sequence=values,
                trace=trace,
                component_versions=component_versions,
                matched_patterns=matched_patterns,
                reason=SEQUENCE_PATTERN_ERROR_CODES["NO_PATTERN_FOUND"],
                failed_at="final_decision",
                error_code=SEQUENCE_PATTERN_ERROR_CODES["NO_PATTERN_FOUND"],
                error_message="No supported exact pattern found.",
                next_values=[],
            ),
        ).to_dict()

    ordered = sorted(candidates, key=lambda item: _PATTERN_PRIORITY.get(item.pattern_type, 999))
    top_priority = _PATTERN_PRIORITY.get(ordered[0].pattern_type, 999)
    top_candidates = [c for c in ordered if _PATTERN_PRIORITY.get(c.pattern_type, 999) == top_priority]

    if len(top_candidates) > 1:
        trace.append(
            {
                "step": "final_decision",
                "status": "ambiguous",
                "candidates": [c.pattern_type for c in top_candidates],
            }
        )
        return SequenceAnalysisResult(
            status="ambiguous",
            pattern_type=None,
            input_sequence=values,
            next_values=[],
            confidence=0.0,
            formula=None,
            component_versions=component_versions,
            trace=trace,
            reason=None,
            matched_patterns=matched_patterns,
            checked_pattern_classes=list(CHECKED_PATTERN_CLASSES),
            trace_meta=_sequence_trace_meta(
                status="ambiguous",
                sequence=sequence,
                normalized_sequence=values,
                trace=trace,
                component_versions=component_versions,
                matched_patterns=matched_patterns,
                reason="SEQUENCE_AMBIGUOUS",
                failed_at="final_decision",
                error_code="SEQUENCE_AMBIGUOUS",
                error_message="Multiple equally ranked pattern candidates.",
                next_values=[],
            ),
        ).to_dict()

    winner = ordered[0]
    preferred_formula = winner.rule
    if winner.pattern_type == "arithmetic":
        for candidate in candidates:
            if candidate.pattern_type == "linear":
                preferred_formula = candidate.rule
                break
    next_values = _generate_next_values(values_f, winner, next_count)
    trace.append(
        {
            "step": "generate_next_values",
            "status": "ok",
            "pattern_type": winner.pattern_type,
            "count": next_count,
            "values": [_fraction_to_number(v) for v in next_values],
        }
    )
    trace.append({"step": "final_decision", "status": "matched", "pattern_type": winner.pattern_type})

    return SequenceAnalysisResult(
        status="matched",
        pattern_type=winner.pattern_type,
        input_sequence=values,
        next_values=[_fraction_to_number(v) for v in next_values],
        confidence=1.0,
        formula=preferred_formula,
        component_versions=component_versions,
        trace=trace,
        reason=None,
        matched_patterns=matched_patterns,
        checked_pattern_classes=list(CHECKED_PATTERN_CLASSES),
        trace_meta=_sequence_trace_meta(
            status="success",
            sequence=sequence,
            normalized_sequence=values,
            trace=trace,
            component_versions=component_versions,
            matched_patterns=matched_patterns,
            reason=None,
            next_values=[_fraction_to_number(v) for v in next_values],
            result={
                "pattern_type": winner.pattern_type,
                "next_values": [_fraction_to_number(v) for v in next_values],
                "formula": preferred_formula,
            },
        ),
    ).to_dict()


def _sequence_trace_meta(
    *,
    status: str,
    sequence: Any,
    normalized_sequence: Any,
    trace: list[dict[str, Any]],
    component_versions: list[dict[str, str]],
    matched_patterns: list[dict[str, Any]],
    reason: str | None,
    next_values: list[int | float],
    failed_at: str | None = None,
    error_code: str | None = None,
    error_message: str | None = None,
    result: Any = "not_applicable",
) -> dict[str, Any]:
    canonical_status = "safe_shutdown" if error_code else ("success" if status == "success" else status)
    return build_trace_meta(
        pipeline="sequence_pattern",
        mode="sequence",
        status=canonical_status,
        user_input=sequence,
        normalized_input=normalized_sequence,
        steps=trace,
        result=result,
        output={"next_values": next_values},
        verification={"status": "bounded_pattern_checks_complete" if status == "success" else "not_applicable"},
        failed_at=failed_at,
        safe_shutdown_reason=error_code if error_code else None,
        error_code=error_code,
        error_message=error_message,
        claim_scope="within_checked_pattern_classes_only",
        extra={
            "component_id": "sequence_pattern_v2",
            "component_version": "v2",
            "component_versions": component_versions,
            "checked_pattern_classes": list(CHECKED_PATTERN_CLASSES),
            "matched_patterns": matched_patterns,
            "stopped_reason": reason,
            "reason": reason,
        },
    )


def _sequence_component_versions() -> list[dict[str, str]]:
    selected: list[dict[str, str]] = []
    for item in get_core_component_versions():
        if item.get("component_id") == "sequence_pattern_v2":
            selected.append(item)
    return selected


def _validate_sequence_input(sequence: Any, options: Any) -> dict[str, Any]:
    if not isinstance(sequence, (list, tuple)):
        return {"status": "error", "reason": SEQUENCE_PATTERN_ERROR_CODES["NOT_LIST"]}
    if len(sequence) == 0:
        return {"status": "error", "reason": SEQUENCE_PATTERN_ERROR_CODES["EMPTY"]}
    if len(sequence) < 2:
        return {"status": "error", "reason": SEQUENCE_PATTERN_ERROR_CODES["TOO_SHORT"]}
    if len(sequence) > DEFAULT_MAX_SEQUENCE_LENGTH:
        return {"status": "error", "reason": SEQUENCE_PATTERN_ERROR_CODES["TOO_LONG"]}

    values: list[int | float] = []
    for item in sequence:
        if isinstance(item, bool) or not isinstance(item, (int, float)):
            return {"status": "error", "reason": SEQUENCE_PATTERN_ERROR_CODES["NON_NUMERIC"]}
        if not math.isfinite(float(item)):
            return {"status": "error", "reason": SEQUENCE_PATTERN_ERROR_CODES["NON_NUMERIC"]}
        if isinstance(item, float) and item.is_integer():
            values.append(int(item))
        else:
            values.append(item)

    parsed_options = _parse_options(options)
    if parsed_options is None:
        return {"status": "error", "reason": SEQUENCE_PATTERN_ERROR_CODES["INVALID_OPTIONS"]}

    return {"status": "ok", "values": values, "options": parsed_options}


def _parse_options(options: Any) -> dict[str, int] | None:
    if options is None:
        return {"next_values": DEFAULT_NEXT_VALUES, "max_patterns": DEFAULT_MAX_PATTERNS}
    if not isinstance(options, dict):
        return None
    next_values = options.get("next_values", DEFAULT_NEXT_VALUES)
    max_patterns = options.get("max_patterns", DEFAULT_MAX_PATTERNS)
    if not isinstance(next_values, int) or next_values < 0 or next_values > 50:
        return None
    if not isinstance(max_patterns, int) or max_patterns <= 0 or max_patterns > 50:
        return None
    return {"next_values": next_values, "max_patterns": max_patterns}


def _detect_constant(values_f: list[Fraction]) -> PatternCandidate | None:
    first = values_f[0]
    if all(v == first for v in values_f):
        return PatternCandidate(
            pattern_type="constant",
            rule=f"a_n = {_fmt_fraction(first)}",
            parameters={"value": first},
            generative=True,
        )
    return None


def _detect_arithmetic(values_f: list[Fraction]) -> PatternCandidate | None:
    difference = values_f[1] - values_f[0]
    for idx in range(2, len(values_f)):
        if values_f[idx] - values_f[idx - 1] != difference:
            return None
    return PatternCandidate(
        pattern_type="arithmetic",
        rule=f"a_(n+1) = a_n + {_fmt_fraction(difference)}",
        parameters={"difference": difference},
        generative=True,
    )


def _build_linear_candidate(start: Fraction, difference: Fraction) -> PatternCandidate:
    slope = difference
    intercept = start - difference
    if intercept == 0:
        rule = f"a_n = {_fmt_fraction(slope)}n"
    elif intercept > 0:
        rule = f"a_n = {_fmt_fraction(slope)}n + {_fmt_fraction(intercept)}"
    else:
        rule = f"a_n = {_fmt_fraction(slope)}n - {_fmt_fraction(abs(intercept))}"
    return PatternCandidate(
        pattern_type="linear",
        rule=rule,
        parameters={"slope": slope, "intercept": intercept, "index_start": 1},
        generative=True,
    )


def _detect_geometric(values_f: list[Fraction]) -> PatternCandidate | None:
    first = values_f[0]
    if first == 0:
        if all(v == 0 for v in values_f):
            ratio = Fraction(0, 1)
        else:
            return None
    else:
        ratio = values_f[1] / first

    for idx in range(1, len(values_f)):
        if values_f[idx - 1] * ratio != values_f[idx]:
            return None

    return PatternCandidate(
        pattern_type="geometric",
        rule=f"a_(n+1) = a_n * {_fmt_fraction(ratio)}",
        parameters={"ratio": ratio},
        generative=True,
    )


def _detect_constant_second_difference(values_f: list[Fraction]) -> PatternCandidate | None:
    if len(values_f) < 3:
        return None
    first_differences = [values_f[idx] - values_f[idx - 1] for idx in range(1, len(values_f))]
    if len(first_differences) < 2:
        return None
    second_differences = [first_differences[idx] - first_differences[idx - 1] for idx in range(1, len(first_differences))]
    if not second_differences:
        return None
    if any(diff != second_differences[0] for diff in second_differences[1:]):
        return None

    return PatternCandidate(
        pattern_type="constant_second_difference",
        rule=f"second differences constant: {_fmt_fraction(second_differences[0])}",
        parameters={"first_differences": first_differences, "second_differences": second_differences},
        generative=True,
    )


def _build_quadratic_candidate(values_f: list[Fraction]) -> PatternCandidate | None:
    if len(values_f) < 3:
        return None
    a1, a2, a3 = values_f[0], values_f[1], values_f[2]
    a_coeff = (a3 - 2 * a2 + a1) / 2
    b_coeff = (a2 - a1) - 3 * a_coeff
    c_coeff = a1 - a_coeff - b_coeff

    for idx, expected in enumerate(values_f, start=1):
        n = Fraction(idx, 1)
        value = a_coeff * n * n + b_coeff * n + c_coeff
        if value != expected:
            return None

    rule = f"a_n = {_fmt_fraction(a_coeff)}*n^2 + {_fmt_fraction(b_coeff)}*n + {_fmt_fraction(c_coeff)}"
    return PatternCandidate(
        pattern_type="quadratic",
        rule=rule,
        parameters={"a": a_coeff, "b": b_coeff, "c": c_coeff, "index_start": 1},
        generative=True,
    )


def _detect_divisibility(values: list[int | float]) -> dict[str, Any] | None:
    int_values = _as_int_values(values)
    if int_values is None:
        return None
    current = 0
    for value in int_values:
        current = gcd(current, abs(value))
    if current <= 1:
        return None
    return {
        "type": "divisibility_pattern",
        "status": "exact",
        "rule": f"all terms divisible by {current}",
        "parameters": {"divisor": current},
        "explains_all_terms": True,
        "complexity": 2,
    }


def _detect_modulo(values: list[int | float]) -> dict[str, Any] | None:
    int_values = _as_int_values(values)
    if int_values is None:
        return None
    current = 0
    for value in int_values:
        current = gcd(current, abs(value))
    if current <= 1:
        return None
    remainder = int_values[0] % current
    if not all((value % current) == remainder for value in int_values):
        return None
    return {
        "type": "modulo_pattern",
        "status": "exact",
        "rule": f"all terms are {remainder} mod {current}",
        "parameters": {"modulus": current, "remainder": remainder},
        "explains_all_terms": True,
        "complexity": 2,
    }


def _generate_next_values(values_f: list[Fraction], winner: PatternCandidate, count: int) -> list[Fraction]:
    if count <= 0:
        return []
    result: list[Fraction] = []
    if winner.pattern_type == "constant":
        value = winner.parameters["value"]
        for _ in range(count):
            result.append(value)
        return result

    if winner.pattern_type == "arithmetic":
        difference = winner.parameters["difference"]
        current = values_f[-1]
        for _ in range(count):
            current = current + difference
            result.append(current)
        return result

    if winner.pattern_type == "geometric":
        ratio = winner.parameters["ratio"]
        current = values_f[-1]
        for _ in range(count):
            current = current * ratio
            result.append(current)
        return result

    if winner.pattern_type in {"quadratic", "constant_second_difference"}:
        if winner.pattern_type == "quadratic":
            a_coeff = winner.parameters["a"]
            b_coeff = winner.parameters["b"]
            c_coeff = winner.parameters["c"]
        else:
            quad = _build_quadratic_candidate(values_f)
            if quad is None:
                return []
            a_coeff = quad.parameters["a"]
            b_coeff = quad.parameters["b"]
            c_coeff = quad.parameters["c"]

        start_n = len(values_f) + 1
        for offset in range(count):
            n = Fraction(start_n + offset, 1)
            result.append(a_coeff * n * n + b_coeff * n + c_coeff)
        return result

    return []


def _candidate_to_pattern(candidate: PatternCandidate) -> dict[str, Any]:
    parameters = {key: _fraction_to_number(value) if isinstance(value, Fraction) else value for key, value in candidate.parameters.items()}
    # preserve nested diff arrays
    if "first_differences" in candidate.parameters:
        parameters["first_differences"] = [_fraction_to_number(v) for v in candidate.parameters["first_differences"]]
    if "second_differences" in candidate.parameters:
        parameters["second_differences"] = [_fraction_to_number(v) for v in candidate.parameters["second_differences"]]

    return {
        "type": candidate.pattern_type,
        "status": "exact",
        "rule": candidate.rule,
        "parameters": parameters,
        "explains_all_terms": True,
        "complexity": _candidate_complexity(candidate.pattern_type),
    }


def _candidate_complexity(pattern_type: str) -> int:
    if pattern_type == "constant":
        return 0
    if pattern_type in {"arithmetic", "linear", "geometric"}:
        return 1
    if pattern_type in {"quadratic", "constant_second_difference"}:
        return 3
    return 2


def _sort_patterns(patterns: list[dict[str, Any]]) -> list[dict[str, Any]]:
    order = {
        "constant": 0,
        "arithmetic": 1,
        "geometric": 2,
        "constant_second_difference": 3,
        "quadratic": 4,
        "linear": 5,
        "divisibility_pattern": 6,
        "modulo_pattern": 7,
    }
    return sorted(patterns, key=lambda p: (int(p.get("complexity", 99)), order.get(str(p.get("type")), 99), str(p.get("type"))))


def _to_fraction(value: int | float) -> Fraction:
    if isinstance(value, int):
        return Fraction(value, 1)
    return Fraction(str(value))


def _fraction_to_number(value: Fraction) -> int | float:
    if value.denominator == 1:
        return int(value.numerator)
    return float(value)


def _fmt_fraction(value: Fraction) -> str:
    if value.denominator == 1:
        return str(value.numerator)
    return f"{value.numerator}/{value.denominator}"


def _as_int_values(values: list[int | float]) -> list[int] | None:
    parsed: list[int] = []
    for value in values:
        if isinstance(value, int):
            parsed.append(value)
            continue
        if isinstance(value, float) and value.is_integer():
            parsed.append(int(value))
            continue
        return None
    return parsed
