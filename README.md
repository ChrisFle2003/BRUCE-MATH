# BRUCE-CORE

BRUCE-CORE ist die Grundlage fuer einen deterministischen Wissens-Baukasten.

Leitregeln:

- No Trace -> No Claim.
- No Silent Overwrite.
- Version Everything.
- Trace Every Claim.

## Aktueller Stand

Dieses Repository enthaelt einen lauffaehigen deterministischen MVP:

- BRUCE-Core (`bruce/core.py`) mit deterministischer Mathe-Pipeline
- `bruce/core.py` bleibt zentraler Orchestrator; interne Logik ist kontrolliert in Teilmodule ausgelagert
- CLI ist in `bruce/cli/` modularisiert (`args.py`, `modes.py`, `renderers.py`, `trace_io.py`)
- MCP ist in `bruce/mcp/` modularisiert (`tools.py`, `schemas.py`, `trace_access.py`, `adapter.py`)
- `bruce/mcp_adapter.py` bleibt als kompatibler Re-Export fuer bestehende Imports erhalten
- CLI (`python3 -m bruce`) mit lokalisierter Hilfe/Fehlerausgabe
- JSON-Module, Templates und Formeln unter `modules/`
- Safe Shutdown bei unklaren oder unsicheren Faellen
- append-only Traces inkl. Index (`traces/index.jsonl`)
- kanonischer Trace-Vertrag fuer Core, Goal Search, Sequence, Simplifier, MCP und Optimizer
- Projektlokale Testumgebung `.venv` mit `pytest`
- Unit-/CLI-Tests unter `tests/`

Release-Dokumentation:

- [CHANGELOG](CHANGELOG.md)
- [RELEASE_NOTES](RELEASE_NOTES.md)
- [TASK_SPEC](docs/TASK_SPEC.md)
- [MCP_ADAPTER](docs/MCP_ADAPTER.md)
- [LANGUAGE_ADAPTER](docs/LANGUAGE_ADAPTER.md)
- [GOAL_SEARCH_SOLVER](docs/GOAL_SEARCH_SOLVER.md)
- [RUNTIME_PIPELINE](docs/RUNTIME_PIPELINE.md)
- [CLI_GOAL_SEARCH](docs/CLI_GOAL_SEARCH.md)
- [KNOWN_SOLUTION_OPTIMIZER](docs/KNOWN_SOLUTION_OPTIMIZER.md)
- [SEQUENCE_PATTERN](docs/SEQUENCE_PATTERN.md)
- [EXPRESSION_TREE](docs/EXPRESSION_TREE.md)
- [FORMULA_VERSIONING](docs/FORMULA_VERSIONING.md)
- [REWRITE_RULES](docs/REWRITE_RULES.md)
- [ALGEBRA_SIMPLIFIER](docs/ALGEBRA_SIMPLIFIER.md)
- [RATIONAL_ARITHMETIC](docs/RATIONAL_ARITHMETIC.md)
- [ROADMAP](docs/ROADMAP.md)
- [EPICS](docs/EPICS.md)
- [BACKLOG](docs/BACKLOG.md)

## Einstieg

1. [CONCEPT](docs/CONCEPT.md) lesen
2. [TECHNICAL_SPEC](docs/TECHNICAL_SPEC.md) lesen
3. [TASKS](docs/TASKS.md) fuer die naechsten Schritte nutzen

## Minimaler CLI-Lauf

```bash
python3 -m bruce "Was ist 17 mal 38?"
```

Addition:

```bash
python3 -m bruce "Was ist 17 plus 38?"
```

English:

```bash
python3 -m bruce "What is 17 times 38?"
```

Localized safe shutdown (English):

```bash
python3 -m bruce "What is 17 divided by 0?"
```

Subtraktion:

```bash
python3 -m bruce "Was ist 17 minus 8?"
```

Division:

```bash
python3 -m bruce "Was ist 21 geteilt durch 3?"
```

Mehrschritt-Ausdruck mit Klammern (ohne `eval`):

```bash
python3 -m bruce "Was ist (2 + 3) * 4?"
```

Unary Minus:

```bash
python3 -m bruce "Was ist -3 + 5?"
```

Unary Plus / Klammern:

```bash
python3 -m bruce "Was ist +(2 + 3) * 4?"
```

Dezimalzahlen (Komma wird akzeptiert):

```bash
python3 -m bruce "Was ist 2,5 plus 1,25?"
```

Wissenschaftliche Notation:

```bash
python3 -m bruce "What is 1e-3 + 2?"
```

Wissenschaftliche Notation (grosses `E`):

```bash
python3 -m bruce "What is 1E-3 + 2?"
```

Fuehrende Dezimalpunkte:

```bash
python3 -m bruce "What is .5 + .25?"
```

## Exact Rational Arithmetic

```bash
python3 -m bruce "1/2 + 1/3" --exact
python3 -m bruce "2^-3" --exact
python3 -m bruce "sqrt(4/9)" --exact
python3 -m bruce "root(8,3)" --exact
```

Siehe [RATIONAL_ARITHMETIC](docs/RATIONAL_ARITHMETIC.md) fuer Scope, JSON-Ausgabe und Trace-Vertrag.

## Linear Equation Solver MVP

```bash
python3 -m bruce "2*x + 3 = 7" --linear-solve
python3 -m bruce "2x + 3 = 7" --linear-solve
python3 -m bruce "2(x + 3) = 10" --linear-solve
```

Siehe [LINEAR_EQUATION_SOLVER](docs/LINEAR_EQUATION_SOLVER.md) fuer Scope, Vor-Normalisierung, Proof-Steps, Probe durch Einsetzen und Grenzen. Eine kleine Fallliste steht im [LINEAR_EQUATION_BENCHMARK](docs/LINEAR_EQUATION_BENCHMARK.md).

## Quadratic Equation Preview MVP

```bash
python3 -m bruce "2x^2 + 3x + 1 = 0" --quadratic-preview
python3 -m bruce "x^2 - 4 = 0" --quadratic-solve
```

Siehe [QUADRATIC_EQUATION_PREVIEW](docs/QUADRATIC_EQUATION_PREVIEW.md) fuer Scope, Standardform, Diskriminanten-Preview und die klare Grenze: Preview ja, Loesen nein. Preview- und Solver-Falllisten stehen im [QUADRATIC_EQUATION_BENCHMARK](docs/QUADRATIC_EQUATION_BENCHMARK.md). Der Solver ist im [QUADRATIC_SOLVER_CONTRACT](docs/QUADRATIC_SOLVER_CONTRACT.md) geregelt und loest nur exakt verifizierbare rationale Nullstellen; irrationale und komplexe Faelle bleiben ohne Loesungsclaim.

Dezimalausgabe mit Komma:

```bash
python3 -m bruce "Was ist 2,5 plus 1,25?" --decimal-style comma
```

Hinweis:
- CLI-Default ist `--decimal-style auto` (`de` -> Komma, `en` -> Punkt).
- Optional explizit: `--decimal-style dot|comma|auto`.
- CLI-Systemmeldungen: `--lang auto|de|en` (Default `auto`).
- CLI-Hilfe kann lokalisiert angezeigt werden, z. B. `python3 -m bruce --help --lang en`.
- Versionsinfo: `python3 -m bruce --version` (optional `--lang en`).

Jeder CLI-Lauf speichert automatisch einen Trace append-only unter:

`traces/YYYY/MM/DD/TRACE-<YYYYmmddHHMMSSffffff>-<6hex>.json`

Zusatzindex fuer schnelle Suche:

`traces/index.jsonl`

Hinweis:
- Der klassische CLI-Pfad persistiert automatisch append-only.
- Explizite Spezialmodi wie `--goal-search`, `--sequence` und `--simplify` persistieren kanonische Traces ebenfalls append-only.
- JSON-Ausgaben enthalten `persisted_trace_path`; Textausgaben zeigen eine `[trace] ...` Zeile.
- Historische Komponenten mit `trace` als Schrittliste behalten diese Liste; der kanonische Wrapper steht in `trace_meta` und `canonical_trace`, die alte Liste zusaetzlich in `legacy_trace`.

## Defensive Public API

- `BruceCore.process(...)` behandelt Nicht-String-Eingaben defensiv und liefert `safe_shutdown` mit `error.code = INVALID_INPUT`.
- `process_goal_search_text(...)` behandelt:
  - Nicht-String-Input als `RUNTIME_PIPELINE_INVALID_INPUT`
  - Nicht-Objekt in `solver_options` als `RUNTIME_PIPELINE_INVALID_OPTIONS`
- MCP-Tools validieren Payloads strikt. Bei Formfehlern:
  - Antwortstatus `invalid_request`
  - kanonischer Trace mit `status = safe_shutdown` und `error.code = MCP_INVALID_REQUEST`

## Bewusst Nicht Im Scope

- kein freier CAS-Solver
- kein `eval`
- keine LLM-Entscheidungslogik im Core/MCP-Layer
- keine Netzwerk-, DB- oder Cloud-Abhaengigkeiten
- keine mathematischen Claims ohne Verification

## Solver-Integration (künftig)

Neue Solver werden nur mit diesem Vertrag aufgenommen:

1. enger, dokumentierter Scope und explizite Ablehnungsfaelle
2. deterministische Verification vor Erfolgs-Claims
3. kanonischer Trace pro Pfad (`trace` oder `trace_meta`/`canonical_trace`)
4. Safe Shutdown statt Raten bei Unsicherheit

Optional mit Trace-Datei:

```bash
python3 -m bruce "Was ist 17 mal 38?" --trace-out examples/trace_run.json
```

Alternativer Trace-Root:

```bash
python3 -m bruce "Was ist 17 mal 38?" --trace-root traces
```

Trace per ID abrufen:

```bash
python3 -m bruce --trace-id TRACE-20260601121530987654-a1b2c3 --trace-root traces
```

Traces listen (optional gefiltert):

```bash
python3 -m bruce --list-traces --trace-root traces --status success --date 2026-05-31 --limit 10
```

Mit Modul-Filter:

```bash
python3 -m bruce --list-traces --trace-root traces --module-id MATH.ARITH.ADDITION.001 --limit 10
```

## Goal Search CLI (explizit)

Goal Search wird nur mit `--goal-search` aktiviert.
Ohne dieses Flag bleibt die klassische Mathe-Pipeline unveraendert.

Erste gefundene Loesung:

```bash
python3 -m bruce "rechne von 1 bis 15" --goal-search --solution-policy first
```

Kuerzester gefundener Weg:

```bash
python3 -m bruce "rechne von 1 bis 15" --goal-search --solution-policy shortest
```

Alle gefundenen Wege innerhalb Grenzen:

```bash
python3 -m bruce "rechne von 2 bis 15" --goal-search --solution-policy all --max-steps 2 --max-solutions 20
```

JSON-Ausgabe:

```bash
python3 -m bruce "rechne von 1 bis 15" --goal-search --output-format json
```

Die JSON-Ausgabe enthaelt einen kanonischen `trace` mit TaskSpec-, Solver-,
Limit- und Claim-Scope-Feldern.

## Algebra Simplifier (API)

Algebra Simplifier MVP v1 vereinfacht einfache algebraische Ausdruecke ueber
das vorhandene, hart begrenzte Rewrite-N-Pass-Profil. Es fuegt keine neuen
Rewrite Rules hinzu.

```python
from bruce.algebra_simplifier import simplify_expression
print(simplify_expression("((x + 0) * 1) + 0"))
```

CLI:

```bash
python3 -m bruce --simplify "((x + 0) * 1) + 0"
python3 -m bruce --simplify "x + 0" --output-format json
```

JSON-Ergebnisse enthalten `trace_meta` als kanonischen Trace-Wrapper; das
Legacy-Feld `trace` bleibt die Schritteliste. Neue Clients koennen
`canonical_trace` nutzen.

## Known Solution Optimizer (API)

Der Known Solution Optimizer prueft bekannte Loesungswege auf kuerzere Pfade
innerhalb expliziter Rewrite-Regeln.

Wichtig:
- Der Optimizer beweist keine neuen mathematischen Wahrheiten.
- Der Optimizer arbeitet nur innerhalb explizit gegebener Rewrite-Regeln.
- Kein Poincare-/BTC-/Allgemein-Beweiser.

## Sequence Pattern (API)

Sequence Pattern V2 ergaenzt eine deterministische Analyse einfacher Zahlenfolgen
innerhalb explizit gepruefter Musterklassen (arithmetic, geometric, quadratic).
Die Ergebnisobjekte enthalten verwendete Komponenten-Versionen im Feld `component_versions`
und im Trace. JSON-/API-Ergebnisse enthalten zusaetzlich `trace_meta` als
kanonischen Trace-Wrapper sowie `canonical_trace`.

Wichtig:
- BRUCE behauptet keine eindeutige Wahrheit ueber Zahlenfolgen.
- BRUCE prueft nur unterstuetzte Musterklassen.

Sequence-CLI (explizit):

```bash
python3 -m bruce --sequence "5,10,15,20,25,30"
python3 -m bruce --sequence "5 10 15 20 25 30"
python3 -m bruce --sequence "5,10,15" --next-values 5
python3 -m bruce --sequence "5,10,15,20" --output-format json
```

## Rewrite Rules (API)

Rewrite Rules MVP v1 kann einfache Expression Trees einmalig mit versionierten Regeln umformen.
Zusaetzlich gibt es ein deterministisches One-Pass-Profil mit genau einem Baumdurchlauf.
Fuer begrenzte Mehrfachdurchlaeufe gibt es ein hart limitiertes N-Pass-Profil.

Beispiele:
- `x + 0 -> x`
- `0 + x -> x`
- `x * 1 -> x`
- `1 * x -> x`
- `x * 0 -> 0`
- `0 * x -> 0`

API-Beispiel:

```bash
python3 - <<'PY'
from bruce.rewrite_rules import analyze_rewrite_once, analyze_rewrite_one_pass
print(analyze_rewrite_once("x + 0"))
print(analyze_rewrite_one_pass("(x + 0) * 1"))
from bruce.rewrite_rules import analyze_rewrite_n_passes
print(analyze_rewrite_n_passes("((x + 0) * 1) + 0", max_passes=3))
PY
```

## Tests

```bash
python3 -m unittest discover -s tests -p 'test_*.py' -v
```

## Struktur (aktuell)

- `docs/` technische und konzeptionelle Spezifikationen
- `modules/` versionierte Modul-Artefakte (inkl. Fixtures)
- `examples/` Beispiel-Traces
- `bruce/` laufender MVP-Core und CLI
  - `core.py` (Orchestrator)
  - `language.py` (deterministische Sprach-/Intent-Erkennung)
  - `calculator.py` (deterministische Rechenlogik ohne `eval`)
  - `module_loader.py` (JSON-Modul-/Template-/Formelauflösung)
  - `template_engine.py` (Template-Rendering)
  - `verifier.py` (Ergebnisverifikation)
  - `trace_logger.py` (Trace-ID, Persistenz, Lookup, Listing)
  - `safety.py` (Safe-Shutdown-Helfer und Fehlercodes)
  - `task_spec.py` (vorbereitende TaskSpec-Validierung, noch ohne Solver-Integration)
  - `language_adapter.py` (deterministischer DE-Adapter: Sprache -> TaskSpec-Kandidat)
  - `goal_search_solver.py` (deterministischer Such-MVP fuer validierte `math.goal_search` TaskSpecs)
  - `runtime_pipeline.py` (optionale Integrations-API: Adapter -> TaskSpec -> Solver)
  - `versioning.py` (kleines, deterministisches Komponenten-Versionierungsmodell)
- `src/` Platzhalter fuer spaetere, staerker modulare Teilkomponenten
- `tests/` Unit- und CLI-Tests fuer den MVP

## Nicht im aktuellen Scope

- keine Web-API
- keine Datenbank
- kein LLM-Core
- keine automatische Umstellung der Standardpipeline auf Goal-Search-Routing
