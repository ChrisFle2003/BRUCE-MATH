# bruce

Dieses Paket enthaelt die laufende Python-MVP-Implementierung von BRUCE-CORE.

Aktueller Inhalt:

- `core.py`: zentraler Orchestrator der Pipeline
- `__main__.py`: CLI fuer klassischen Pfad plus expliziten Goal-Search- und Sequence-Pattern-Modus
- `__init__.py`: Paket-Metadaten (Version)
- `language.py`: deterministische Sprach-/Intent-Erkennung
- `calculator.py`: Rechenlogik inkl. Ausdrucksauswertung (ohne `eval`)
- `module_loader.py`: Laden und Aufloesen von JSON-Modulen/Formeln/Templates
- `template_engine.py`: deterministisches Antwort-Rendering aus Templates
- `verifier.py`: Ergebnis- und Formelabgleich
- `trace_logger.py`: append-only Trace-Persistenz, Index, Lookup, Listing
  - inkl. kanonischem Trace-Wrapper (`trace_schema_version` 1.1.0) und `trace_meta` fuer Legacy-Schrittlisten
- `safety.py`: Safe-Shutdown-Bausteine und Fehlercodes
- `task_spec.py`: TaskSpec-Validierung fuer `math.goal_search`
- `language_adapter.py`: deterministische DE-Pattern -> TaskSpec-Kandidat (mit Validator-Aufruf)
- `goal_search_solver.py`: deterministische Suche mit Policies (`first|shortest|all_within_limits|time_limited`)
- `runtime_pipeline.py`: Integrations-API (Language Adapter -> TaskSpec -> Solver) inkl. Safe-Shutdown-Pfad fuer ungueltige Inputs
- `known_solution.py`: Validierung und Kostenbasis fuer KnownSolutionSpec
- `known_solution_optimizer.py`: deterministischer Optimizer fuer bekannte Loesungswege innerhalb expliziter Rewrite-Regeln
- `sequence_pattern.py`: deterministische Sequence-Pattern-V2-Analyse (arithmetisch/geometrisch/quadratisch)
- `expression.py`: deterministischer Expression-Tree-MVP (Knotenmodell, Parser, Serialisierung, Analyse-Trace)
- `versioning.py`: kleines, deterministisches Komponenten-Versionierungsmodell fuer Parser/Patterns/Module
- `rewrite_rules.py`: Rewrite Rules MVP v1 fuer einfache, versionierte Einzelschritt-Umformungen
  - inkl. `rewrite_one_pass(...)` und `analyze_rewrite_one_pass(...)` (deterministisches Post-Order-Profil)
  - inkl. `rewrite_n_passes(...)` und `analyze_rewrite_n_passes(...)` (hart begrenztes N-Pass-Profil)
- `algebra_simplifier.py`: Algebra Simplifier MVP v1 als API-Schicht ueber bounded Rewrite-N-Passes
  - CLI explizit via `python3 -m bruce --simplify "x + 0"`

Trace-Vertrag:

- Core und Runtime liefern `trace` als kanonisches Objekt.
- Sequence und Simplifier behalten `trace` als Legacy-Schritteliste und liefern den kanonischen Wrapper zusaetzlich als `trace_meta` und `canonical_trace`; `legacy_trace` ist die explizite Migrationskopie der alten Liste.
- MCP-Validierungsfehler liefern immer einen Safe-Shutdown-Trace mit `error.code` und `error.message`.
- Rewrite-Schritte enthalten `rule_id`, `version` und `rule_version`.
- CLI-Spezialmodi persistieren ihre kanonischen Traces append-only.
- Der MCP-Repeated-Addition-Optimizer und seine Regel sind als `v1` in `versioning.py` registriert.

Scope des aktuellen MVP:

- Fachbereich: Mathe
- Wissensbasis: versionierte JSON-Module
- kein LLM-Core
- keine Datenbank
- kein allgemeiner Mathematikbeweiser
- keine Internet-/OEIS-Abfrage
