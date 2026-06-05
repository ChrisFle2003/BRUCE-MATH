from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from .. import __version__
from ..algebra_simplifier import simplify_expression
from ..core import BruceCore
from ..linear_equation import detect_linear_equation, solve_linear_equation
from ..quadratic_equation import preview_quadratic_equation, solve_quadratic_equation
from ..rational_arithmetic import evaluate_rational_expression
from ..runtime_pipeline import process_goal_search_text
from ..sequence_pattern import analyze_sequence
from ..trace_schema import safe_shutdown_trace
from .args import (
    SIMPLIFY_USE_QUERY_SENTINEL,
    build_parser,
    cli_text,
    normalize_cli_argv,
    prescan_help_language,
    resolve_cli_language,
    validate_mode_conflicts,
)
from .renderers import (
    parse_sequence_input,
    render_goal_search_output,
    render_linear_preview_output,
    render_linear_solver_output,
    render_quadratic_preview_output,
    render_quadratic_solver_output,
    render_rational_output,
    render_sequence_output,
    render_simplify_output,
)
from .trace_io import persist_result_trace


def main(argv: list[str] | None = None) -> int:
    raw_argv = list(argv) if isinstance(argv, list) else sys.argv[1:]
    help_language = prescan_help_language(raw_argv)
    parser = build_parser(help_language)
    args = parser.parse_args(normalize_cli_argv(raw_argv))

    if args.simplify == SIMPLIFY_USE_QUERY_SENTINEL:
        if isinstance(args.query, str) and args.query.strip():
            args.simplify = args.query
            args.query = None
        else:
            missing_query_language = "en" if args.lang == "en" else "de"
            parser.error(cli_text(missing_query_language, "mode_missing_query"))

    cli_language = resolve_cli_language(args.lang, args.query)
    core = BruceCore(decimal_style=args.decimal_style)
    trace_root = Path(args.trace_root)

    if args.version:
        print(
            cli_text(
                cli_language,
                "version_text",
                version=__version__,
                languages="de,en",
                operations="multiply,add,subtract,divide,expression_eval",
                trace_schema="1.0.0",
            )
        )
        return 0

    if args.list_traces:
        if args.query or args.trace_id:
            parser.error(cli_text(cli_language, "mode_list_conflict"))
        records = core.list_trace_records(
            trace_root=trace_root,
            status=args.status or None,
            day=args.date or None,
            module_id=args.module_id or None,
            limit=max(1, args.limit),
        )
        print(json.dumps(records, ensure_ascii=False, indent=2))
        return 0

    if args.trace_id:
        if args.query:
            parser.error(cli_text(cli_language, "mode_trace_conflict"))
        found = core.lookup_trace_by_id(args.trace_id, trace_root=trace_root)
        if found is None:
            print(cli_text(cli_language, "trace_not_found", trace_id=args.trace_id))
            return 1
        print(json.dumps(found, ensure_ascii=False, indent=2))
        return 0

    validate_mode_conflicts(args, parser, cli_language)

    sequence_mode = args.sequence is not None
    simplify_mode = args.simplify is not None
    exact_mode = bool(args.exact)
    linear_preview_mode = bool(args.linear_preview)
    linear_solve_mode = bool(args.linear_solve)
    quadratic_preview_mode = bool(args.quadratic_preview)
    quadratic_solve_mode = bool(args.quadratic_solve)

    if sequence_mode:
        parsed_sequence = parse_sequence_input(args.sequence)
        if parsed_sequence is None:
            sequence_result = _invalid_sequence_result(args.sequence)
        else:
            sequence_result = analyze_sequence(
                parsed_sequence,
                options={"next_values": args.next_values},
            )

        sequence_trace_path = persist_result_trace(
            result=sequence_result,
            core=core,
            trace_root=trace_root,
        )
        if args.output_format == "json":
            print(json.dumps(sequence_result, ensure_ascii=False, indent=2))
            return 0

        print(render_sequence_output(sequence_result))
        if sequence_trace_path is not None:
            print(f"[trace] {sequence_trace_path}")
        return 0

    if simplify_mode:
        simplify_result = simplify_expression(args.simplify)
        simplify_trace_path = persist_result_trace(
            result=simplify_result,
            core=core,
            trace_root=trace_root,
        )
        if args.output_format == "json":
            print(json.dumps(simplify_result, ensure_ascii=False, indent=2))
            return 0

        print(render_simplify_output(simplify_result))
        if simplify_trace_path is not None:
            print(f"[trace] {simplify_trace_path}")
        return 0

    if not args.query:
        parser.error(cli_text(cli_language, "mode_missing_query"))

    if linear_preview_mode:
        linear_result = detect_linear_equation(args.query)
        linear_trace_path = persist_result_trace(
            result=linear_result,
            core=core,
            trace_root=trace_root,
        )
        if args.output_format == "json":
            print(json.dumps(linear_result, ensure_ascii=False, indent=2))
            return 0

        print(render_linear_preview_output(linear_result))
        if linear_trace_path is not None:
            print(f"[trace] {linear_trace_path}")
        return 0

    if linear_solve_mode:
        linear_result = solve_linear_equation(args.query)
        linear_trace_path = persist_result_trace(
            result=linear_result,
            core=core,
            trace_root=trace_root,
        )
        if args.output_format == "json":
            print(json.dumps(linear_result, ensure_ascii=False, indent=2))
            return 0

        print(render_linear_solver_output(linear_result))
        if linear_trace_path is not None:
            print(f"[trace] {linear_trace_path}")
        return 0

    if quadratic_preview_mode:
        quadratic_result = preview_quadratic_equation(args.query)
        quadratic_trace_path = persist_result_trace(
            result=quadratic_result,
            core=core,
            trace_root=trace_root,
        )
        if args.output_format == "json":
            print(json.dumps(quadratic_result, ensure_ascii=False, indent=2))
            return 0

        print(render_quadratic_preview_output(quadratic_result))
        if quadratic_trace_path is not None:
            print(f"[trace] {quadratic_trace_path}")
        return 0

    if quadratic_solve_mode:
        quadratic_result = solve_quadratic_equation(args.query)
        quadratic_trace_path = persist_result_trace(
            result=quadratic_result,
            core=core,
            trace_root=trace_root,
        )
        if args.output_format == "json":
            print(json.dumps(quadratic_result, ensure_ascii=False, indent=2))
            return 0

        print(render_quadratic_solver_output(quadratic_result))
        if quadratic_trace_path is not None:
            print(f"[trace] {quadratic_trace_path}")
        return 0

    if exact_mode:
        rational_result = evaluate_rational_expression(args.query)
        rational_trace_path = persist_result_trace(
            result=rational_result,
            core=core,
            trace_root=trace_root,
        )
        if args.output_format == "json":
            print(json.dumps(rational_result, ensure_ascii=False, indent=2))
            return 0

        print(render_rational_output(rational_result))
        if rational_trace_path is not None:
            print(f"[trace] {rational_trace_path}")
        return 0

    if args.goal_search:
        if args.time_limit_seconds is not None and args.time_limit_minutes is not None:
            parser.error(cli_text(cli_language, "time_limit_conflict"))

        solver_options = build_goal_search_options(args)
        processed = process_goal_search_text(args.query, solver_options=solver_options)
        goal_trace_path = persist_result_trace(
            result=processed,
            core=core,
            trace_root=trace_root,
        )

        if args.output_format == "json":
            print(json.dumps(processed, ensure_ascii=False, indent=2))
            return 0

        print(render_goal_search_output(processed))
        if goal_trace_path is not None:
            print(f"[trace] {goal_trace_path}")
        return 0

    processed = core.process(args.query)
    print(processed.output)

    auto_path = core.persist_trace_append_only(processed.trace, trace_root=trace_root)
    print(f"[trace] {auto_path}")

    if args.trace_out:
        out_path = Path(args.trace_out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(
            json.dumps(processed.trace, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    return 0


def build_goal_search_options(args: argparse.Namespace) -> dict[str, Any]:
    options: dict[str, Any] = {
        "solution_policy": args.solution_policy,
    }
    if isinstance(args.max_solutions, int) and args.max_solutions > 0:
        options["max_solutions"] = args.max_solutions
    if isinstance(args.max_steps, int) and args.max_steps > 0:
        options["max_steps"] = args.max_steps
    if isinstance(args.max_visited_states, int) and args.max_visited_states > 0:
        options["max_visited_states"] = args.max_visited_states
    if isinstance(args.time_limit_seconds, (int, float)) and args.time_limit_seconds > 0:
        options["time_limit_seconds"] = float(args.time_limit_seconds)
    if isinstance(args.time_limit_minutes, (int, float)) and args.time_limit_minutes > 0:
        options["time_limit_seconds"] = float(args.time_limit_minutes) * 60.0
    return options


def _invalid_sequence_result(raw_input: Any) -> dict[str, Any]:
    legacy_trace = [{"step": "parse_sequence", "status": "error", "reason": "SEQUENCE_PARSE_ERROR"}]
    trace_meta = safe_shutdown_trace(
        pipeline="sequence_pattern",
        mode="sequence",
        user_input=raw_input,
        normalized_input=[],
        failed_at="parse_sequence",
        reason="SEQUENCE_PARSE_ERROR",
        message="Sequence input could not be parsed.",
        steps=legacy_trace,
        extra={
            "component_id": "sequence_pattern_v2",
            "component_version": "v2",
            "checked_pattern_classes": [],
            "matched_patterns": [],
            "reason": "SEQUENCE_PARSE_ERROR",
        },
    )
    return {
        "status": "invalid_input",
        "input_sequence": [],
        "pattern_type": None,
        "next_values": [],
        "confidence": 0.0,
        "formula": None,
        "reason": "SEQUENCE_PARSE_ERROR",
        "trace": legacy_trace,
        "checked_pattern_classes": [],
        "matched_patterns": [],
        "trace_meta": trace_meta,
        "legacy_trace": list(legacy_trace),
        "canonical_trace": dict(trace_meta),
    }
