from __future__ import annotations

import argparse

SIMPLIFY_USE_QUERY_SENTINEL = "__CLI_USE_QUERY__"


class LocalizedArgumentParser(argparse.ArgumentParser):
    def __init__(self, *args: object, ui_language: str = "de", **kwargs: object):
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


def detect_cli_language(query: str | None) -> str:
    if not query:
        return "de"
    lowered = query.strip().lower()
    if lowered.startswith("what is") or lowered.startswith("how much is"):
        return "en"
    return "de"


def cli_text(language: str, key: str, **kwargs: str) -> str:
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


def resolve_cli_language(selected: str, query: str | None) -> str:
    if selected in {"de", "en"}:
        return selected
    return detect_cli_language(query)


def prescan_help_language(argv: list[str]) -> str:
    for i, token in enumerate(argv):
        if token == "--lang" and i + 1 < len(argv):
            if argv[i + 1] in {"de", "en"}:
                return argv[i + 1]
        if token.startswith("--lang="):
            value = token.split("=", 1)[1]
            if value in {"de", "en"}:
                return value
    return "de"


def build_parser(language: str) -> argparse.ArgumentParser:
    parser = LocalizedArgumentParser(
        description=cli_text(language, "description"),
        add_help=False,
        ui_language=language,
    )
    parser.add_argument("-h", "--help", action="help", help=cli_text(language, "help_help"))
    parser.add_argument("query", nargs="?", help=cli_text(language, "query_help"))
    parser.add_argument("--trace-out", default="", help=cli_text(language, "trace_out_help"))
    parser.add_argument("--trace-root", default="traces", help=cli_text(language, "trace_root_help"))
    parser.add_argument("--trace-id", default="", help=cli_text(language, "trace_id_help"))
    parser.add_argument("--list-traces", action="store_true", help=cli_text(language, "list_traces_help"))
    parser.add_argument("--status", default="", help=cli_text(language, "status_help"))
    parser.add_argument("--date", default="", help=cli_text(language, "date_help"))
    parser.add_argument("--module-id", default="", help=cli_text(language, "module_id_help"))
    parser.add_argument("--limit", type=int, default=20, help=cli_text(language, "limit_help"))
    parser.add_argument(
        "--decimal-style",
        choices=["dot", "comma", "auto"],
        default="auto",
        help=cli_text(language, "decimal_style_help"),
    )
    parser.add_argument("--lang", choices=["auto", "de", "en"], default="auto", help=cli_text(language, "lang_help"))
    parser.add_argument("--version", action="store_true", help=cli_text(language, "version_help"))
    parser.add_argument("--goal-search", action="store_true", help=cli_text(language, "goal_search_help"))
    parser.add_argument("--sequence", default=None, help=cli_text(language, "sequence_help"))
    parser.add_argument(
        "--simplify",
        nargs="?",
        const=SIMPLIFY_USE_QUERY_SENTINEL,
        default=None,
        help=cli_text(language, "simplify_help"),
    )
    parser.add_argument("--exact", "--rational", action="store_true", help=cli_text(language, "exact_help"))
    parser.add_argument("--linear-preview", action="store_true", help=cli_text(language, "linear_preview_help"))
    parser.add_argument("--linear-solve", action="store_true", help=cli_text(language, "linear_solve_help"))
    parser.add_argument("--quadratic-preview", action="store_true", help=cli_text(language, "quadratic_preview_help"))
    parser.add_argument("--quadratic-solve", action="store_true", help=cli_text(language, "quadratic_solve_help"))
    parser.add_argument(
        "--solution-policy",
        choices=["first", "shortest", "all", "time_limited"],
        default="first",
        help=cli_text(language, "solution_policy_help"),
    )
    parser.add_argument("--max-solutions", type=int, default=None, help=cli_text(language, "max_solutions_help"))
    parser.add_argument("--max-steps", type=int, default=None, help=cli_text(language, "max_steps_help"))
    parser.add_argument("--max-visited-states", type=int, default=None, help=cli_text(language, "max_visited_help"))
    parser.add_argument("--time-limit-seconds", type=float, default=None, help=cli_text(language, "time_limit_seconds_help"))
    parser.add_argument("--time-limit-minutes", type=float, default=None, help=cli_text(language, "time_limit_minutes_help"))
    parser.add_argument("--output-format", choices=["text", "json"], default="text", help=cli_text(language, "output_format_help"))
    parser.add_argument("--next-values", type=int, default=3, help=cli_text(language, "next_values_help"))
    return parser


def normalize_cli_argv(argv: list[str]) -> list[str]:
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


def validate_mode_conflicts(args: argparse.Namespace, parser: argparse.ArgumentParser, cli_language: str) -> None:
    sequence_mode = args.sequence is not None
    simplify_mode = args.simplify is not None
    exact_mode = bool(args.exact)
    linear_preview_mode = bool(args.linear_preview)
    linear_solve_mode = bool(args.linear_solve)
    quadratic_preview_mode = bool(args.quadratic_preview)
    quadratic_solve_mode = bool(args.quadratic_solve)

    if sequence_mode and args.goal_search:
        parser.error(cli_text(cli_language, "mode_sequence_goal_conflict"))
    if sequence_mode and args.query:
        parser.error(cli_text(cli_language, "mode_sequence_query_conflict"))
    if simplify_mode and args.goal_search:
        parser.error(cli_text(cli_language, "mode_simplify_goal_conflict"))
    if simplify_mode and sequence_mode:
        parser.error(cli_text(cli_language, "mode_simplify_sequence_conflict"))
    if simplify_mode and args.query:
        parser.error(cli_text(cli_language, "mode_simplify_query_conflict"))
    if exact_mode and (args.goal_search or sequence_mode or simplify_mode):
        parser.error(cli_text(cli_language, "mode_exact_conflict"))
    if linear_preview_mode and (
        args.goal_search
        or sequence_mode
        or simplify_mode
        or exact_mode
        or linear_solve_mode
        or quadratic_preview_mode
        or quadratic_solve_mode
    ):
        parser.error(cli_text(cli_language, "mode_linear_preview_conflict"))
    if linear_solve_mode and (
        args.goal_search
        or sequence_mode
        or simplify_mode
        or exact_mode
        or linear_preview_mode
        or quadratic_preview_mode
        or quadratic_solve_mode
    ):
        parser.error(cli_text(cli_language, "mode_linear_solve_conflict"))
    if quadratic_preview_mode and (
        args.goal_search
        or sequence_mode
        or simplify_mode
        or exact_mode
        or linear_preview_mode
        or linear_solve_mode
        or quadratic_solve_mode
    ):
        parser.error(cli_text(cli_language, "mode_quadratic_preview_conflict"))
    if quadratic_solve_mode and (
        args.goal_search
        or sequence_mode
        or simplify_mode
        or exact_mode
        or linear_preview_mode
        or linear_solve_mode
        or quadratic_preview_mode
    ):
        parser.error(cli_text(cli_language, "mode_quadratic_solve_conflict"))
    if args.next_values < 0 or args.next_values > 50:
        parser.error(cli_text(cli_language, "next_values_invalid"))
