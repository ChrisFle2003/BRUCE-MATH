# Repository Analysis

## Ist-Zustand

Das Repository enthaelt einen lauffaehigen deterministischen MVP von BRUCE-CORE.

Relevante Runtime-Dateien:

- `bruce/core.py` (zentraler Orchestrator)
- `bruce/__main__.py` (CLI)
- `bruce/language.py` (deterministische Sprach-/Intent-Logik)
- `bruce/calculator.py` (deterministische Mathematik)
- `bruce/module_loader.py` (JSON-Modulauflösung)
- `bruce/template_engine.py` (Template-Rendering)
- `bruce/verifier.py` (Verifikation)
- `bruce/trace_logger.py` (Trace-Audit-Trail)
- `bruce/safety.py` (Safe Shutdown)
- `bruce/task_spec.py` (deterministische Vorbereitung fuer TaskSpec-Validierung)
- `bruce/language_adapter.py` (deterministische DE-Eingaben -> TaskSpec-Kandidaten)
- `bruce/goal_search_solver.py` (deterministische, begrenzte Suche fuer validierte goal_search-TaskSpecs)
- `bruce/runtime_pipeline.py` (Goal-Search-Runtime: Sprache -> TaskSpec -> Solver, inkl. Safe-Shutdown-Absicherung)
- `bruce/known_solution.py` (KnownSolutionSpec-Validierung und Kostenbasis)
- `bruce/known_solution_optimizer.py` (deterministische Optimierung bekannter Loesungswege innerhalb Rewrite-Regeln)
- `bruce/sequence_pattern.py` (deterministische Sequence-Pattern-V2-Analyse inkl. arithmetic/geometric/quadratic)
- `bruce/expression.py` (deterministischer Expression-Tree-MVP mit einfachem Klammer-Support und Komponenten-Version-Trace)
- `bruce/versioning.py` (kleines, statisches Komponenten-Versionierungsmodell)
- `bruce/rewrite_rules.py` (Rewrite Rules MVP v1 fuer einfache, versionierte Einzelschritt-Umformungen)
- `bruce/__main__.py` enthaelt explizite CLI-Modi fuer klassisch, Goal Search und Sequence Pattern
- `modules/` (versionierte JSON-Module, Formeln, Templates)
- `tests/` (Unit- und CLI-Tests)

## Technischer Fokus

- Deterministischer Core, kein freies LLM-Antwortverhalten
- Mathe als aktueller Fachbereich
- Dateibasierte, append-only Trace-Persistenz mit Index
- kanonischer Trace-Vertrag fuer Core, Runtime, CLI-Spezialmodi, MCP und Komponentenpfade
- Verifikation ohne `eval`
- kontrollierte Pfadoptimierung nur innerhalb expliziter Regelgraphen
- kontrollierte Sequenzmusteranalyse nur innerhalb explizit gepruefter Musterklassen
- explizite Komponenten-Versionen fuer Expression- und Sequence-Analyse in Ergebnis und Trace
- explizite Rewrite-Regel-Versionen im Rewrite-Trace
- deterministisches One-Pass-Rewrite-Profil (Post-Order) als separater, versionierter Schritt
- deterministisches, hart begrenztes N-Pass-Rewrite-Profil fuer kontrollierte Mehrfachdurchlaeufe

## Was bewusst nicht enthalten ist

- keine Web-API
- keine Datenbank
- kein LLM-Core
- keine weiteren Fachmodule ausser Mathe
- kein automatisch erzwungenes Goal-Search-Routing in der zentralen `BruceCore.process(...)` Pipeline
- keine automatische/riskante Solver-Einbindung in `BruceCore.process(...)`
- kein allgemeiner Mathematikbeweiser und kein Poincare-Solver
- keine OEIS-/Internet-basierte Musterableitung

## Risiken / offene Punkte

- Der Orchestrator `core.py` ist weiterhin der zentrale Einstiegspunkt; weitere Feingranularitaet kann spaeter folgen, ist aber aktuell bewusst nicht erzwungen.
- Einige historische Komponenten behalten `trace` als Liste; der kanonische Wrapper liegt dort in `trace_meta` und `canonical_trace`.
- CLI-Spezialmodi persistieren kanonische Traces append-only und geben in JSON `persisted_trace_path` aus.
- Der aktuelle MVP-Scope ist bewusst eng; Erweiterungen auf weitere Fachbereiche sind nicht Teil des aktuellen Stands.
- Goal Search ist in der CLI bewusst explizit (`--goal-search`) und bleibt vom klassischen Pfad getrennt.
- Sequence Pattern ist in der CLI bewusst explizit (`--sequence`) und bleibt vom klassischen Pfad getrennt.
- Langfristige Governance fuer Modul-Freigaben und Versionierungsprozesse bleibt als organisatorischer Punkt offen.


## Algebra Simplifier MVP v1

- `bruce/algebra_simplifier.py` kapselt das bestehende bounded `rewrite_n_passes`-Profil.
- Es fuegt keine neuen mathematischen Rewrite Rules hinzu.
- Ergebnisse enthalten `before`, `after`, angewendete Regeln, Komponenten-Versionen und Trace.
