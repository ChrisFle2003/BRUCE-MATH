from __future__ import annotations

import re
from typing import Any


def render_goal_search_output(processed: dict[str, Any]) -> str:
    status = str(processed.get("status") or "safe_shutdown")
    solver_result = processed.get("solver_result") if isinstance(processed.get("solver_result"), dict) else {}
    trace = processed.get("trace") if isinstance(processed.get("trace"), dict) else {}
    if status == "safe_shutdown":
        reason = trace.get("safe_shutdown_reason")
        trace_line = f"\nTrace ID: {trace.get('trace_id')}" if trace.get("trace_id") else ""
        return f"BRUCE Goal Search\n\nStatus: safe_shutdown{trace_line}\nReason: {reason}\n\n{processed.get('output')}"

    lines = [
        "BRUCE Goal Search",
        "",
        f"Status: {status}",
        f"Policy: {solver_result.get('solution_policy')}",
        f"Start: {solver_result.get('start')}",
        f"Target: {solver_result.get('target')}",
        f"Solutions found: {solver_result.get('solutions_found')}",
        f"Complete within limits: {'yes' if solver_result.get('complete') else 'no'}",
    ]
    if trace.get("trace_id"):
        lines.append(f"Trace ID: {trace.get('trace_id')}")

    solutions = solver_result.get("solutions")
    if isinstance(solutions, list) and solutions:
        lines.append("")
        lines.append("Solutions:")
        for i, solution in enumerate(solutions, start=1):
            rendered = render_solution_steps(solution)
            lines.append(f"{i}. {rendered}")

    lines.extend(
        [
            "",
            "Search limits:",
            f"max_steps = {solver_result.get('max_steps')}",
            f"max_solutions = {solver_result.get('max_solutions')}",
            f"max_visited_states = {solver_result.get('max_visited_states')}",
            f"operand_limit = {solver_result.get('operand_limit')}",
            f"visited_states = {solver_result.get('visited_states')}",
        ]
    )

    reason = solver_result.get("reason")
    if reason:
        lines.append(f"reason = {reason}")

    lines.extend(
        [
            "",
            "Note:",
            "The result only claims coverage within the configured limits.",
        ]
    )
    return "\n".join(lines)


def render_solution_steps(solution: Any) -> str:
    if not isinstance(solution, dict):
        return "(invalid solution)"
    steps = solution.get("steps")
    if not isinstance(steps, list) or not steps:
        return str(solution.get("result"))
    rendered: list[str] = []
    for step in steps:
        if isinstance(step, dict):
            expr = step.get("expression")
            if isinstance(expr, str):
                rendered.append(expr)
    if not rendered:
        return str(solution.get("result"))
    return "; ".join(rendered)


def parse_sequence_input(raw: str) -> list[int | float] | None:
    normalized = re.sub(r"[;,]+", " ", raw.strip())
    normalized = re.sub(r"\s+", " ", normalized).strip()
    if not normalized:
        return []
    tokens = normalized.split(" ")
    values: list[int | float] = []
    for token in tokens:
        if not token:
            continue
        try:
            parsed = float(token)
        except ValueError:
            return None
        if parsed.is_integer():
            values.append(int(parsed))
        else:
            values.append(parsed)
    return values


def render_simplify_output(result: dict[str, Any]) -> str:
    status = str(result.get("status") or "invalid_input")
    trace_meta = result.get("trace_meta") if isinstance(result.get("trace_meta"), dict) else {}
    lines = [
        "BRUCE Algebra Simplifier",
        "",
        f"Status: {status}",
        f"Before: {result.get('before')}",
        f"After: {result.get('after')}",
        f"Changed: {'yes' if result.get('changed') else 'no'}",
        f"Passes executed: {result.get('passes_executed')}",
        f"Stopped reason: {result.get('stopped_reason')}",
    ]
    if trace_meta.get("trace_id"):
        lines.append(f"Trace ID: {trace_meta.get('trace_id')}")

    applied_rules = result.get("applied_rules")
    if isinstance(applied_rules, list) and applied_rules:
        lines.append("")
        lines.append("Applied rules:")
        for idx, item in enumerate(applied_rules, start=1):
            if not isinstance(item, dict):
                continue
            lines.append(
                f"{idx}. pass {item.get('pass_index')}: {item.get('rule_id')}@{item.get('version')}"
            )

    lines.extend(
        [
            "",
            "Note:",
            "Only the configured bounded rewrite profile was used.",
        ]
    )
    return "\n".join(lines)


def render_rational_output(result: dict[str, Any]) -> str:
    status = str(result.get("status") or "invalid_input")
    payload = result.get("result") if isinstance(result.get("result"), dict) else {}
    trace_meta = result.get("trace_meta") if isinstance(result.get("trace_meta"), dict) else {}
    lines = [
        "BRUCE Rational Arithmetic",
        "",
        f"Status: {status}",
        f"Input: {result.get('input')}",
    ]
    if payload.get("text") is not None:
        lines.append(f"Result: {payload.get('text')}")
    else:
        error = result.get("error") if isinstance(result.get("error"), dict) else {}
        lines.append(f"Error: {error.get('code')}")
    lines.append(f"Claim scope: {result.get('claim_scope')}")
    if trace_meta.get("trace_id"):
        lines.append(f"Trace ID: {trace_meta.get('trace_id')}")
    return "\n".join(lines)


def render_linear_preview_output(result: dict[str, Any]) -> str:
    status = str(result.get("status") or "invalid_input")
    trace_meta = result.get("trace_meta") if isinstance(result.get("trace_meta"), dict) else {}
    lines = [
        "BRUCE Linear Equation Preview",
        "",
        f"Status: {status}",
        f"Input: {result.get('input')}",
    ]
    if status == "recognized":
        lines.extend(
            [
                f"LHS: {result.get('lhs')}",
                f"RHS: {result.get('rhs')}",
                f"Variable: {result.get('variable')}",
            ]
        )
    else:
        error = result.get("error") if isinstance(result.get("error"), dict) else {}
        lines.append(f"Error: {error.get('code')}")
    lines.append(f"Claim scope: {result.get('claim_scope')}")
    lines.append("Note: solving is not implemented in this sprint")
    if trace_meta.get("trace_id"):
        lines.append(f"Trace ID: {trace_meta.get('trace_id')}")
    return "\n".join(lines)


def render_linear_solver_output(result: dict[str, Any]) -> str:
    status = str(result.get("status") or "invalid_input")
    verification = result.get("verification") if isinstance(result.get("verification"), dict) else {}
    payload = result.get("result") if isinstance(result.get("result"), dict) else {}
    trace_meta = result.get("trace_meta") if isinstance(result.get("trace_meta"), dict) else {}
    lines = [
        "BRUCE Linear Equation Solver",
        "",
        f"Status: {status}",
        f"Input: {result.get('input')}",
    ]
    if status == "solved":
        lines.append(f"Result: {payload.get('text')}")
    elif status == "no_solution":
        lines.append("Result: no solution")
    elif status == "infinite_solutions":
        lines.append("Result: infinitely many solutions")
    else:
        error = result.get("error") if isinstance(result.get("error"), dict) else {}
        lines.append(f"Error: {error.get('code')}")
    lines.append(f"Verification: {verification.get('status')}")
    lines.append(f"Claim scope: {result.get('claim_scope')}")
    if trace_meta.get("trace_id"):
        lines.append(f"Trace ID: {trace_meta.get('trace_id')}")
    return "\n".join(lines)


def render_quadratic_preview_output(result: dict[str, Any]) -> str:
    status = str(result.get("status") or "invalid_input")
    verification = result.get("verification") if isinstance(result.get("verification"), dict) else {}
    trace_meta = result.get("trace_meta") if isinstance(result.get("trace_meta"), dict) else {}
    standard_form = result.get("standard_form") if isinstance(result.get("standard_form"), dict) else {}
    discriminant = result.get("discriminant_preview") if isinstance(result.get("discriminant_preview"), dict) else {}
    discriminant_value = discriminant.get("value") if isinstance(discriminant.get("value"), dict) else {}
    solver_contract = result.get("solver_contract") if isinstance(result.get("solver_contract"), dict) else {}
    lines = [
        "BRUCE Quadratic Equation Preview",
        "",
        f"Status: {status}",
        f"Input: {result.get('input')}",
    ]
    if status in {"recognized", "not_quadratic"}:
        lines.extend(
            [
                f"Classification: {result.get('classification')}",
                f"Degree: {result.get('degree')}",
                f"Standard form: {standard_form.get('text')}",
                "Result: not solved",
            ]
        )
        if discriminant:
            lines.append(
                f"Discriminant preview: {discriminant_value.get('text')} ({discriminant.get('classification')})"
            )
        if solver_contract:
            lines.append(f"Solver contract: {solver_contract.get('status')}")
    else:
        error = result.get("error") if isinstance(result.get("error"), dict) else {}
        lines.append(f"Error: {error.get('code')}")
    lines.append(f"Verification: {verification.get('status')}")
    lines.append(f"Claim scope: {result.get('claim_scope')}")
    note = result.get("note")
    if note:
        lines.append(f"Note: {note}")
    if trace_meta.get("trace_id"):
        lines.append(f"Trace ID: {trace_meta.get('trace_id')}")
    return "\n".join(lines)


def render_quadratic_solver_output(result: dict[str, Any]) -> str:
    status = str(result.get("status") or "invalid_input")
    verification = result.get("verification") if isinstance(result.get("verification"), dict) else {}
    trace_meta = result.get("trace_meta") if isinstance(result.get("trace_meta"), dict) else {}
    standard_form = result.get("standard_form") if isinstance(result.get("standard_form"), dict) else {}
    solver_contract = result.get("solver_contract") if isinstance(result.get("solver_contract"), dict) else {}
    payload = result.get("result") if isinstance(result.get("result"), dict) else {}
    lines = [
        "BRUCE Quadratic Equation Solver",
        "",
        f"Status: {status}",
        f"Input: {result.get('input')}",
    ]
    if standard_form:
        lines.append(f"Standard form: {standard_form.get('text')}")
    if status == "solved":
        lines.append(f"Result: {payload.get('text')}")
        lines.append(f"Solution set: {payload.get('solution_set')}")
    elif status == "unsupported_solution_type":
        lines.append("Result: not solved")
    else:
        error = result.get("error") if isinstance(result.get("error"), dict) else {}
        if error:
            lines.append(f"Error: {error.get('code')}")
        else:
            lines.append("Result: not solved")
    lines.append(f"Verification: {verification.get('status')}")
    lines.append(f"Claim scope: {result.get('claim_scope')}")
    if solver_contract:
        lines.append(f"Solver contract: {solver_contract.get('status')}")
    note = result.get("note")
    if note:
        lines.append(f"Note: {note}")
    if trace_meta.get("trace_id"):
        lines.append(f"Trace ID: {trace_meta.get('trace_id')}")
    return "\n".join(lines)


def render_sequence_output(result: dict[str, Any]) -> str:
    status = str(result.get("status") or "invalid_input")
    trace_meta = result.get("trace_meta") if isinstance(result.get("trace_meta"), dict) else {}
    lines = [
        "BRUCE Sequence Pattern",
        "",
        f"Status: {status}",
    ]
    if trace_meta.get("trace_id"):
        lines.append(f"Trace ID: {trace_meta.get('trace_id')}")

    sequence = result.get("input_sequence")
    if not isinstance(sequence, list):
        sequence = result.get("sequence")
    if isinstance(sequence, list):
        rendered_sequence = ", ".join(str(value) for value in sequence)
        lines.append(f"Sequence: {rendered_sequence}")

    if status == "invalid_input":
        lines.extend(["", f"Reason: {result.get('reason')}"])
        return "\n".join(lines)

    pattern_type = result.get("pattern_type")
    formula = result.get("formula")
    if pattern_type:
        lines.append(f"Pattern: {pattern_type}")
    if formula:
        lines.append(f"Formula: {formula}")

    patterns = result.get("matched_patterns")
    if not isinstance(patterns, list):
        patterns = result.get("patterns")
    if isinstance(patterns, list) and patterns:
        lines.append("")
        lines.append("Patterns:")
        for idx, pattern in enumerate(patterns, start=1):
            if not isinstance(pattern, dict):
                continue
            p_type = pattern.get("type")
            rule = pattern.get("rule")
            p_status = pattern.get("status")
            lines.append(f"{idx}. {p_type}")
            lines.append(f"   Rule: {rule}")
            lines.append(f"   Status: {p_status}")

    next_values = result.get("next_values")
    if isinstance(next_values, list) and next_values:
        lines.append("")
        lines.append("Next values:")
        lines.append(", ".join(str(value) for value in next_values))

    checked = result.get("checked_pattern_classes")
    if isinstance(checked, list):
        lines.append("")
        lines.append("Trace:")
        lines.append(f"checked_pattern_classes = {', '.join(str(v) for v in checked)}")
        lines.append("claim_scope = within_checked_pattern_classes_only")

    trace = result.get("trace")
    if isinstance(trace, list) and trace:
        lines.append("")
        lines.append("Trace steps:")
        for item in trace[:6]:
            if isinstance(item, dict):
                step = item.get("step")
                step_status = item.get("status")
                lines.append(f"- {step}: {step_status}")

    if status == "no_match":
        lines.extend(
            [
                "",
                "BRUCE found no supported exact pattern for the given sequence.",
                "Claim:",
                "Only the configured pattern classes were checked.",
            ]
        )
        return "\n".join(lines)

    if status == "ambiguous":
        lines.extend(
            [
                "",
                "BRUCE found multiple equally ranked pattern candidates.",
                "No next values are generated for ambiguous results.",
            ]
        )
        return "\n".join(lines)

    lines.extend(
        [
            "",
            "Note:",
            "BRUCE does not claim this is the only possible explanation of the sequence.",
        ]
    )
    return "\n".join(lines)
