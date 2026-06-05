from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

from . import __version__
from .algebra_simplifier import simplify_expression
from .core import BruceCore
from .linear_equation import detect_linear_equation, solve_linear_equation
from .quadratic_equation import preview_quadratic_equation, solve_quadratic_equation
from .rational_arithmetic import evaluate_rational_expression
from .runtime_pipeline import process_goal_search_text
from .sequence_pattern import analyze_sequence
from .trace_logger import build_trace_meta


class LocalizedArgumentParser(argparse.ArgumentParser):
    def __init__(self, *args, ui_language: str = "de", **kwargs):
        self.ui_language = ui_language
        super().__init__(*args, **kwargs)

    def _localize_help_text(self, text: str) -> str:
        if self.ui_language != "de":
            return text
        return (
            text.replace("usage: ", "Verwendung: ")
            .replace("\npositional arguments:\n", "\nPositionale Argumente:\n")
            .replace("\noptions:\n", "\nOptionen:\n")
        )

    def format_help(self) -> str:
        return self._localize_help_text(super().format_help())

    def format_usage(self) -> str:
        return self._localize_help_text(super().format_usage())


def _detect_cli_language(query: str | None) -> str:
    if not query:
        return "de"
    lowered = query.strip().lower()
    if lowered.startswith("what is") or lowered.startswith("how much is"):
        return "en"
    return "de"


def _cli_text(language: str, key: str, **kwargs: str) -> str:
    messages = {
        "de": {
            "description": "BRUCE-CORE minimales CLI",
            "query_help": "Nutzeranfrage, z. B. 'Was ist 17 mal 38?'",
            "help_help": "Diese Hilfemeldung anzeigen und beenden.",
            "trace_out_help": "Optionaler Pfad zum Schreiben der Trace-JSON-Datei.",
            "trace_root_help": "Root-Verzeichnis fuer automatische append-only Trace-Speicherung.",
            "trace_id_help": "Bestehenden Trace per trace_id laden und ausgeben.",
            "list_traces_help": "Trace-Eintraege aus dem Index mit optionalen Filtern listen.",
            "status_help": "Optionaler Status-Filter fuer --list-traces.",
            "date_help": "Optionaler Datumsfilter YYYY-MM-DD fuer --list-traces.",
            "module_id_help": "Optionaler module_id-Filter fuer --list-traces.",
            "limit_help": "Maximale Anzahl der Trace-Eintraege fuer --list-traces.",
            "decimal_style_help": "Dezimaltrennzeichen fuer gerenderte Ausgabewerte.",
            "lang_help": "Sprache fuer CLI-Systemmeldungen und Hilfe.",
            "version_help": "BRUCE-CORE-Version und Faehigkeiten anzeigen.",
            "goal_search_help": "Explizit den Goal-Search-Pfad nutzen.",
            "simplify_help": "Explizit den Algebra-Simplifier-Pfad nutzen.",
            "exact_help": "Explizit exakte Bruchrechnung nutzen.",
            "linear_preview_help": "Explizit lineare Gleichungen nur erkennen, nicht loesen.",
            "linear_solve_help": "Explizit lineare Gleichungen im MVP-Scope loesen.",
            "quadratic_preview_help": "Explizit quadratische Gleichungskandidaten nur erkennen, nicht loesen.",
            "quadratic_solve_help": "Explizit quadratische Gleichungen mit exakt rationalen Nullstellen loesen.",
            "solution_policy_help": "Suchstrategie: first|shortest|all|time_limited.",
            "max_solutions_help": "Maximale Anzahl gefundener Loesungen im Goal-Search-Modus.",
            "max_steps_help": "Maximale Schritttiefe fuer Goal Search (ueberschreibt TaskSpec).",
            "max_visited_help": "Maximale Anzahl besuchter Zustaende.",
            "time_limit_seconds_help": "Hartes Zeitlimit in Sekunden fuer Goal Search.",
            "time_limit_minutes_help": "Hartes Zeitlimit in Minuten fuer Goal Search.",
            "output_format_help": "Ausgabeformat fuer Goal Search: text oder json.",
            "sequence_help": "Explizit den Sequence-Pattern-Pfad nutzen.",
            "next_values_help": "Anzahl vorhergesagter Folgewerte fuer --sequence.",
            "mode_list_conflict": "Nutze --list-traces ohne query und ohne --trace-id.",
            "mode_trace_conflict": "Nutze entweder query ODER --trace-id, nicht beides.",
            "mode_missing_query": "Bitte eine query angeben oder --trace-id nutzen.",
            "time_limit_conflict": "Nutze entweder --time-limit-seconds ODER --time-limit-minutes, nicht beides.",
            "mode_sequence_goal_conflict": "Nutze --sequence nicht zusammen mit --goal-search.",
            "mode_sequence_query_conflict": "Nutze --sequence ohne zusaetzliches query-Argument.",
            "mode_simplify_goal_conflict": "Nutze --simplify nicht zusammen mit --goal-search.",
            "mode_simplify_sequence_conflict": "Nutze --simplify nicht zusammen mit --sequence.",
            "mode_simplify_query_conflict": "Nutze --simplify ohne zusaetzliches query-Argument.",
            "mode_exact_conflict": "Nutze --exact nicht zusammen mit --goal-search, --sequence oder --simplify.",
            "mode_linear_preview_conflict": "Nutze --linear-preview nicht zusammen mit --goal-search, --sequence, --simplify, --exact, --linear-solve, --quadratic-preview oder --quadratic-solve.",
            "mode_linear_solve_conflict": "Nutze --linear-solve nicht zusammen mit --goal-search, --sequence, --simplify, --exact, --linear-preview, --quadratic-preview oder --quadratic-solve.",
            "mode_quadratic_preview_conflict": "Nutze --quadratic-preview nicht zusammen mit --goal-search, --sequence, --simplify, --exact, --linear-preview, --linear-solve oder --quadratic-solve.",
            "mode_quadratic_solve_conflict": "Nutze --quadratic-solve nicht zusammen mit --goal-search, --sequence, --simplify, --exact, --linear-preview, --linear-solve oder --quadratic-preview.",
            "next_values_invalid": "Nutze --next-values als Integer zwischen 0 und 50.",
            "trace_not_found": "Trace nicht gefunden: {trace_id}",
            "version_text": (
                "BRUCE-CORE Version: {version}\n"
                "Unterstuetzte Sprachen: {languages}\n"
                "Unterstuetzte Operationen: {operations}\n"
                "Trace-Schema: {trace_schema}"
            ),
        },
        "en": {
            "description": "BRUCE-CORE minimal CLI",
            "query_help": "User query, e.g. 'What is 17 times 38?'",
            "help_help": "Show this help message and exit.",
            "trace_out_help": "Optional path to write the trace JSON file.",
            "trace_root_help": "Root directory for automatic append-only trace storage.",
            "trace_id_help": "Lookup and print an existing trace by trace_id.",
            "list_traces_help": "List trace records from index with optional filters.",
            "status_help": "Optional status filter for --list-traces.",
            "date_help": "Optional date filter YYYY-MM-DD for --list-traces.",
            "module_id_help": "Optional module_id filter for --list-traces.",
            "limit_help": "Maximum number of trace records for --list-traces.",
            "decimal_style_help": "Decimal separator style for rendered output values.",
            "lang_help": "Language for CLI system messages and help.",
            "version_help": "Show BRUCE-CORE version and capabilities.",
            "goal_search_help": "Use the explicit goal-search pipeline.",
            "simplify_help": "Use the explicit algebra-simplifier pipeline.",
            "exact_help": "Use exact rational arithmetic.",
            "linear_preview_help": "Preview linear equation recognition only; do not solve.",
            "linear_solve_help": "Solve linear equations within the explicit MVP scope.",
            "quadratic_preview_help": "Preview quadratic equation candidates only; do not solve.",
            "quadratic_solve_help": "Solve quadratic equations with exact rational roots only.",
            "solution_policy_help": "Search policy: first|shortest|all|time_limited.",
            "max_solutions_help": "Maximum number of found solutions in goal-search mode.",
            "max_steps_help": "Maximum search depth for goal search (overrides TaskSpec).",
            "max_visited_help": "Maximum number of visited states.",
            "time_limit_seconds_help": "Hard time limit in seconds for goal search.",
            "time_limit_minutes_help": "Hard time limit in minutes for goal search.",
            "output_format_help": "Goal-search output format: text or json.",
            "sequence_help": "Use the explicit sequence-pattern pipeline.",
            "next_values_help": "Number of predicted next values for --sequence.",
            "mode_list_conflict": "Use --list-traces without query and without --trace-id.",
            "mode_trace_conflict": "Use either query OR --trace-id, not both.",
            "mode_missing_query": "Please provide a query or use --trace-id.",
            "time_limit_conflict": "Use either --time-limit-seconds OR --time-limit-minutes, not both.",
            "mode_sequence_goal_conflict": "Use --sequence without --goal-search.",
            "mode_sequence_query_conflict": "Use --sequence without an extra query argument.",
            "mode_simplify_goal_conflict": "Use --simplify without --goal-search.",
            "mode_simplify_sequence_conflict": "Use --simplify without --sequence.",
            "mode_simplify_query_conflict": "Use --simplify without an extra query argument.",
            "mode_exact_conflict": "Use --exact without --goal-search, --sequence, or --simplify.",
            "mode_linear_preview_conflict": "Use --linear-preview without --goal-search, --sequence, --simplify, --exact, --linear-solve, --quadratic-preview, or --quadratic-solve.",
            "mode_linear_solve_conflict": "Use --linear-solve without --goal-search, --sequence, --simplify, --exact, --linear-preview, --quadratic-preview, or --quadratic-solve.",
            "mode_quadratic_preview_conflict": "Use --quadratic-preview without --goal-search, --sequence, --simplify, --exact, --linear-preview, --linear-solve, or --quadratic-solve.",
            "mode_quadratic_solve_conflict": "Use --quadratic-solve without --goal-search, --sequence, --simplify, --exact, --linear-preview, --linear-solve, or --quadratic-preview.",
            "next_values_invalid": "Use --next-values as an integer between 0 and 50.",
            "trace_not_found": "Trace not found: {trace_id}",
            "version_text": (
                "BRUCE-CORE Version: {version}\n"
                "Supported languages: {languages}\n"
                "Supported operations: {operations}\n"
                "Trace schema: {trace_schema}"
            ),
        },
    }
    lang = "en" if language == "en" else "de"
    template = messages[lang][key]
    return template.format(**kwargs)


def _resolve_cli_language(selected: str, query: str | None) -> str:
    if selected in {"de", "en"}:
        return selected
    return _detect_cli_language(query)


def _prescan_help_language(argv: list[str]) -> str:
    for i, token in enumerate(argv):
        if token == "--lang" and i + 1 < len(argv):
            if argv[i + 1] in {"de", "en"}:
                return argv[i + 1]
        if token.startswith("--lang="):
            value = token.split("=", 1)[1]
            if value in {"de", "en"}:
                return value
    return "de"


def _build_parser(language: str) -> argparse.ArgumentParser:
    parser = LocalizedArgumentParser(
        description=_cli_text(language, "description"),
        add_help=False,
        ui_language=language,
    )
    parser.add_argument("-h", "--help", action="help", help=_cli_text(language, "help_help"))
    parser.add_argument("query", nargs="?", help=_cli_text(language, "query_help"))
    parser.add_argument(
        "--trace-out",
        default="",
        help=_cli_text(language, "trace_out_help"),
    )
    parser.add_argument(
        "--trace-root",
        default="traces",
        help=_cli_text(language, "trace_root_help"),
    )
    parser.add_argument(
        "--trace-id",
        default="",
        help=_cli_text(language, "trace_id_help"),
    )
    parser.add_argument(
        "--list-traces",
        action="store_true",
        help=_cli_text(language, "list_traces_help"),
    )
    parser.add_argument(
        "--status",
        default="",
        help=_cli_text(language, "status_help"),
    )
    parser.add_argument(
        "--date",
        default="",
        help=_cli_text(language, "date_help"),
    )
    parser.add_argument(
        "--module-id",
        default="",
        help=_cli_text(language, "module_id_help"),
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=20,
        help=_cli_text(language, "limit_help"),
    )
    parser.add_argument(
        "--decimal-style",
        choices=["dot", "comma", "auto"],
        default="auto",
        help=_cli_text(language, "decimal_style_help"),
    )
    parser.add_argument(
        "--lang",
        choices=["auto", "de", "en"],
        default="auto",
        help=_cli_text(language, "lang_help"),
    )
    parser.add_argument(
        "--version",
        action="store_true",
        help=_cli_text(language, "version_help"),
    )
    parser.add_argument(
        "--goal-search",
        action="store_true",
        help=_cli_text(language, "goal_search_help"),
    )
    parser.add_argument(
        "--sequence",
        default=None,
        help=_cli_text(language, "sequence_help"),
    )
    parser.add_argument(
        "--simplify",
        default=None,
        help=_cli_text(language, "simplify_help"),
    )
    parser.add_argument(
        "--exact",
        "--rational",
        action="store_true",
        help=_cli_text(language, "exact_help"),
    )
    parser.add_argument(
        "--linear-preview",
        action="store_true",
        help=_cli_text(language, "linear_preview_help"),
    )
    parser.add_argument(
        "--linear-solve",
        action="store_true",
        help=_cli_text(language, "linear_solve_help"),
    )
    parser.add_argument(
        "--quadratic-preview",
        action="store_true",
        help=_cli_text(language, "quadratic_preview_help"),
    )
    parser.add_argument(
        "--quadratic-solve",
        action="store_true",
        help=_cli_text(language, "quadratic_solve_help"),
    )
    parser.add_argument(
        "--solution-policy",
        choices=["first", "shortest", "all", "time_limited"],
        default="first",
        help=_cli_text(language, "solution_policy_help"),
    )
    parser.add_argument(
        "--max-solutions",
        type=int,
        default=None,
        help=_cli_text(language, "max_solutions_help"),
    )
    parser.add_argument(
        "--max-steps",
        type=int,
        default=None,
        help=_cli_text(language, "max_steps_help"),
    )
    parser.add_argument(
        "--max-visited-states",
        type=int,
        default=None,
        help=_cli_text(language, "max_visited_help"),
    )
    parser.add_argument(
        "--time-limit-seconds",
        type=float,
        default=None,
        help=_cli_text(language, "time_limit_seconds_help"),
    )
    parser.add_argument(
        "--time-limit-minutes",
        type=float,
        default=None,
        help=_cli_text(language, "time_limit_minutes_help"),
    )
    parser.add_argument(
        "--output-format",
        choices=["text", "json"],
        default="text",
        help=_cli_text(language, "output_format_help"),
    )
    parser.add_argument(
        "--next-values",
        type=int,
        default=3,
        help=_cli_text(language, "next_values_help"),
    )
    return parser


def main() -> int:
    help_language = _prescan_help_language(sys.argv[1:])
    parser = _build_parser(help_language)
    args = parser.parse_args(_normalize_cli_argv(sys.argv[1:]))

    cli_language = _resolve_cli_language(args.lang, args.query)
    core = BruceCore(decimal_style=args.decimal_style)
    trace_root = Path(args.trace_root)
    if args.version:
        print(
            _cli_text(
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
            parser.error(_cli_text(cli_language, "mode_list_conflict"))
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
            parser.error(_cli_text(cli_language, "mode_trace_conflict"))
        found = core.lookup_trace_by_id(args.trace_id, trace_root=trace_root)
        if found is None:
            print(_cli_text(cli_language, "trace_not_found", trace_id=args.trace_id))
            return 1
        print(json.dumps(found, ensure_ascii=False, indent=2))
        return 0

    sequence_mode = args.sequence is not None
    simplify_mode = args.simplify is not None
    exact_mode = bool(args.exact)
    linear_preview_mode = bool(args.linear_preview)
    linear_solve_mode = bool(args.linear_solve)
    quadratic_preview_mode = bool(args.quadratic_preview)
    quadratic_solve_mode = bool(args.quadratic_solve)
    if sequence_mode and args.goal_search:
        parser.error(_cli_text(cli_language, "mode_sequence_goal_conflict"))
    if sequence_mode and args.query:
        parser.error(_cli_text(cli_language, "mode_sequence_query_conflict"))
    if simplify_mode and args.goal_search:
        parser.error(_cli_text(cli_language, "mode_simplify_goal_conflict"))
    if simplify_mode and sequence_mode:
        parser.error(_cli_text(cli_language, "mode_simplify_sequence_conflict"))
    if simplify_mode and args.query:
        parser.error(_cli_text(cli_language, "mode_simplify_query_conflict"))
    if exact_mode and (args.goal_search or sequence_mode or simplify_mode):
        parser.error(_cli_text(cli_language, "mode_exact_conflict"))
    if linear_preview_mode and (args.goal_search or sequence_mode or simplify_mode or exact_mode or linear_solve_mode or quadratic_preview_mode or quadratic_solve_mode):
        parser.error(_cli_text(cli_language, "mode_linear_preview_conflict"))
    if linear_solve_mode and (args.goal_search or sequence_mode or simplify_mode or exact_mode or linear_preview_mode or quadratic_preview_mode or quadratic_solve_mode):
        parser.error(_cli_text(cli_language, "mode_linear_solve_conflict"))
    if quadratic_preview_mode and (args.goal_search or sequence_mode or simplify_mode or exact_mode or linear_preview_mode or linear_solve_mode or quadratic_solve_mode):
        parser.error(_cli_text(cli_language, "mode_quadratic_preview_conflict"))
    if quadratic_solve_mode and (args.goal_search or sequence_mode or simplify_mode or exact_mode or linear_preview_mode or linear_solve_mode or quadratic_preview_mode):
        parser.error(_cli_text(cli_language, "mode_quadratic_solve_conflict"))
    if args.next_values < 0 or args.next_values > 50:
        parser.error(_cli_text(cli_language, "next_values_invalid"))

    if sequence_mode:
        parsed_sequence = _parse_sequence_input(args.sequence)
        if parsed_sequence is None:
            sequence_result = {
                "status": "invalid_input",
                "input_sequence": [],
                "pattern_type": None,
                "next_values": [],
                "confidence": 0.0,
                "formula": None,
                "reason": "SEQUENCE_PARSE_ERROR",
                "trace": [
                    {"step": "parse_sequence", "status": "error", "reason": "SEQUENCE_PARSE_ERROR"},
                ],
                "checked_pattern_classes": [],
                "matched_patterns": [],
            }
            sequence_result["trace_meta"] = build_trace_meta(
                pipeline="sequence_pattern",
                mode="sequence",
                status="safe_shutdown",
                user_input=args.sequence,
                normalized_input=[],
                steps=sequence_result["trace"],
                failed_at="parse_sequence",
                safe_shutdown_reason="SEQUENCE_PARSE_ERROR",
                error_code="SEQUENCE_PARSE_ERROR",
                error_message="Sequence input could not be parsed.",
                output=None,
                result=None,
                verification={"status": "not_reached"},
                claim_scope="no_claim_safe_shutdown",
                extra={
                    "component_id": "sequence_pattern_v2",
                    "component_version": "v2",
                    "checked_pattern_classes": [],
                    "matched_patterns": [],
                    "reason": "SEQUENCE_PARSE_ERROR",
                },
            )
            sequence_result["legacy_trace"] = list(sequence_result["trace"])
            sequence_result["canonical_trace"] = dict(sequence_result["trace_meta"])
        else:
            sequence_result = analyze_sequence(
                parsed_sequence,
                options={"next_values": args.next_values},
            )

        sequence_trace_path = _persist_result_trace(
            result=sequence_result,
            core=core,
            trace_root=trace_root,
        )
        if args.output_format == "json":
            print(json.dumps(sequence_result, ensure_ascii=False, indent=2))
            return 0

        print(_render_sequence_output(sequence_result))
        if sequence_trace_path is not None:
            print(f"[trace] {sequence_trace_path}")
        return 0

    if simplify_mode:
        simplify_result = simplify_expression(args.simplify)
        simplify_trace_path = _persist_result_trace(
            result=simplify_result,
            core=core,
            trace_root=trace_root,
        )
        if args.output_format == "json":
            print(json.dumps(simplify_result, ensure_ascii=False, indent=2))
            return 0

        print(_render_simplify_output(simplify_result))
        if simplify_trace_path is not None:
            print(f"[trace] {simplify_trace_path}")
        return 0

    if not args.query:
        parser.error(_cli_text(cli_language, "mode_missing_query"))

    if linear_preview_mode:
        linear_result = detect_linear_equation(args.query)
        linear_trace_path = _persist_result_trace(
            result=linear_result,
            core=core,
            trace_root=trace_root,
        )
        if args.output_format == "json":
            print(json.dumps(linear_result, ensure_ascii=False, indent=2))
            return 0

        print(_render_linear_preview_output(linear_result))
        if linear_trace_path is not None:
            print(f"[trace] {linear_trace_path}")
        return 0

    if linear_solve_mode:
        linear_result = solve_linear_equation(args.query)
        linear_trace_path = _persist_result_trace(
            result=linear_result,
            core=core,
            trace_root=trace_root,
        )
        if args.output_format == "json":
            print(json.dumps(linear_result, ensure_ascii=False, indent=2))
            return 0

        print(_render_linear_solver_output(linear_result))
        if linear_trace_path is not None:
            print(f"[trace] {linear_trace_path}")
        return 0

    if quadratic_preview_mode:
        quadratic_result = preview_quadratic_equation(args.query)
        quadratic_trace_path = _persist_result_trace(
            result=quadratic_result,
            core=core,
            trace_root=trace_root,
        )
        if args.output_format == "json":
            print(json.dumps(quadratic_result, ensure_ascii=False, indent=2))
            return 0

        print(_render_quadratic_preview_output(quadratic_result))
        if quadratic_trace_path is not None:
            print(f"[trace] {quadratic_trace_path}")
        return 0

    if quadratic_solve_mode:
        quadratic_result = solve_quadratic_equation(args.query)
        quadratic_trace_path = _persist_result_trace(
            result=quadratic_result,
            core=core,
            trace_root=trace_root,
        )
        if args.output_format == "json":
            print(json.dumps(quadratic_result, ensure_ascii=False, indent=2))
            return 0

        print(_render_quadratic_solver_output(quadratic_result))
        if quadratic_trace_path is not None:
            print(f"[trace] {quadratic_trace_path}")
        return 0

    if exact_mode:
        rational_result = evaluate_rational_expression(args.query)
        rational_trace_path = _persist_result_trace(
            result=rational_result,
            core=core,
            trace_root=trace_root,
        )
        if args.output_format == "json":
            print(json.dumps(rational_result, ensure_ascii=False, indent=2))
            return 0

        print(_render_rational_output(rational_result))
        if rational_trace_path is not None:
            print(f"[trace] {rational_trace_path}")
        return 0

    if args.goal_search:
        if args.time_limit_seconds is not None and args.time_limit_minutes is not None:
            parser.error(_cli_text(cli_language, "time_limit_conflict"))

        solver_options = _build_goal_search_options(args)
        processed = process_goal_search_text(args.query, solver_options=solver_options)
        goal_trace_path = _persist_result_trace(
            result=processed,
            core=core,
            trace_root=trace_root,
        )

        if args.output_format == "json":
            print(json.dumps(processed, ensure_ascii=False, indent=2))
            return 0

        print(_render_goal_search_output(processed))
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


def _persist_result_trace(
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


def _build_goal_search_options(args: argparse.Namespace) -> dict[str, Any]:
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


def _render_goal_search_output(processed: dict[str, Any]) -> str:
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
            rendered = _render_solution_steps(solution)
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


def _render_solution_steps(solution: Any) -> str:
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


def _parse_sequence_input(raw: str) -> list[int | float] | None:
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


def _normalize_cli_argv(argv: list[str]) -> list[str]:
    normalized = list(argv)
    known_long_options = {
        "--trace-out",
        "--trace-root",
        "--trace-id",
        "--list-traces",
        "--status",
        "--date",
        "--module-id",
        "--limit",
        "--decimal-style",
        "--lang",
        "--version",
        "--goal-search",
        "--sequence",
        "--simplify",
        "--exact",
        "--rational",
        "--linear-preview",
        "--linear-solve",
        "--quadratic-preview",
        "--solution-policy",
        "--max-solutions",
        "--max-steps",
        "--max-visited-states",
        "--time-limit-seconds",
        "--time-limit-minutes",
        "--output-format",
        "--next-values",
    }
    idx = 0
    while idx < len(normalized) - 1:
        token = normalized[idx]
        nxt = normalized[idx + 1]
        if token == "--sequence" and nxt.startswith("-") and nxt not in known_long_options:
            normalized[idx] = f"--sequence={nxt}"
            del normalized[idx + 1]
            continue
        if token == "--simplify" and nxt.startswith("-") and nxt not in known_long_options:
            normalized[idx] = f"--simplify={nxt}"
            del normalized[idx + 1]
            continue
        idx += 1
    return normalized


def _render_simplify_output(result: dict[str, Any]) -> str:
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


def _render_rational_output(result: dict[str, Any]) -> str:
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


def _render_linear_preview_output(result: dict[str, Any]) -> str:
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


def _render_linear_solver_output(result: dict[str, Any]) -> str:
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


def _render_quadratic_preview_output(result: dict[str, Any]) -> str:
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
            lines.append(f"Discriminant preview: {discriminant_value.get('text')} ({discriminant.get('classification')})")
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


def _render_quadratic_solver_output(result: dict[str, Any]) -> str:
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


def _render_sequence_output(result: dict[str, Any]) -> str:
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
        lines.extend(
            [
                "",
                f"Reason: {result.get('reason')}",
            ]
        )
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


if __name__ == "__main__":
    raise SystemExit(main())
