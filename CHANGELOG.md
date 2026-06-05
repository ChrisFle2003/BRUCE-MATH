# Changelog

Alle nennenswerten Aenderungen an BRUCE-CORE werden in dieser Datei dokumentiert.

## [0.1.2] - 2026-06-05

### Added

- Exakte rationale Potenzen im Rational-Modus (`^`) mit harten Limits.
- Exakte rationale Wurzeln im Rational-Modus (`sqrt(...)`, `root(..., degree)`).
- Neuer Benchmark `tests/test_rational_linear_benchmark.py` fuer Rational/Power/Root/Linear/Safe-Shutdown.
- Neue Dokumentation `docs/RATIONAL_LINEAR_BENCHMARK.md`.

### Changed

- Rational-Trace erweitert um `proof_steps` und `component_versions`.
- Deterministische Rational-Fehlercodes erweitert: `POWER_*`, `ROOT_*`.
- Linear-Teilpfade (`split_equation`, `extract_linear_terms`) liefern jetzt kanonisches `trace_meta`/`canonical_trace`.
- Core-Safe-Shutdown setzt jetzt explizit `result = null` und `claim_scope = no_claim_safe_shutdown`.
- CLI entkoppelt: `bruce/__main__.py` ist nur noch Einstieg; Logik in `bruce/cli/{args,modes,renderers,trace_io}.py`.
- MCP entkoppelt: Tool-Logik in `bruce/mcp/{tools,schemas,trace_access,adapter}.py`; `bruce/mcp_adapter.py` bleibt kompatibler Re-Export.
- Runtime defensiver: ungueltige `solver_options`-Typen werden als `RUNTIME_PIPELINE_INVALID_OPTIONS` safe-shutdown behandelt.
- Trace-Helfer zentralisiert: `build_trace_meta`-Nutzung laeuft fuer Solver-/Legacy-Wrapper ueber `bruce/trace_schema.py`.
- Solver intern modularisiert ohne Scope-Erweiterung:
  - `bruce/linear_equation_parser.py`
  - `bruce/quadratic_equation_parser.py`
- Trace-/Error-Bausteine fuer Solver intern modularisiert ohne API-Aenderung:
  - `bruce/linear_equation_trace.py`
  - `bruce/quadratic_equation_trace.py`

## [0.1.0] - 2026-05-31

### Added

- Dokumentationsbasis fuer BRUCE-CORE unter `docs/`:
  - Repository-Analyse
  - Konzept, technische Spezifikation, API-Scope
  - Testplan, Modul-/Trace-/Safety-/Error-/Versioning-Modelle
  - Codex Strict Mode Leitlinien
- MVP-Implementierung als deterministische CLI-Pipeline:
  - Eingabeanalyse, Routing, Modulladen, Verifikation
  - Safe Shutdown statt spekulativer Antworten
  - Trace-Erzeugung pro Anfrage
- Trace-Persistenz:
  - append-only Trace-Dateien unter `traces/YYYY/MM/DD/`
  - append-only Index `traces/index.jsonl`
  - Trace-Lookup per `trace_id`
  - Trace-Listing mit Filtern (`status`, `date`, `module_id`, `limit`)
- Mathe-Module und versionierte Artefakte:
  - Multiplikation
  - Addition
  - Subtraktion
  - Division (inkl. Division-durch-0-Safe-Shutdown)
  - Ausdrucksmodul fuer Klammern/Operator-Prioritaet (ohne `eval`)
- Parser-Erweiterungen:
  - Mehrschritt-Ausdruecke via Shunting-Yard/RPN
  - Unary Minus
  - Dezimalzahlen (inkl. Komma-Eingabe)
- Lokalisierung:
  - Ausgabe-Templates fuer `de` und `en`
  - lokalisierte Safe-Shutdown-Ausgaben (`de`/`en`)
  - lokalisierte CLI-Systemmeldungen (`--lang auto|de|en`)
  - lokalisierte CLI-Hilfe (`--help` mit DE/EN-Headern)
- Dezimal-Ausgabeformat:
  - `--decimal-style dot|comma|auto`
  - `auto` orientiert sich an erkannter Sprache (`de` -> Komma, `en` -> Punkt)
- Versionsausgabe:
  - `--version` mit lokalisierter Capability-Uebersicht

### Security

- Kein `eval` fuer Formeln oder Ausdrucksauswertung.
- Deterministischer Safe-Shutdown-Pfad bei Unsicherheit/Fehlern.

### Testing

- Umfangreiche Unit-/Integration-/CLI-Testabdeckung fuer:
  - Routing und Modulauswahl
  - Safe-Shutdown-Szenarien
  - Trace-Persistenz und -Lookup
  - Mehrsprachigkeit und lokalisierte CLI/Help/Version-Ausgaben
