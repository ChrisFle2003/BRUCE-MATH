# TRACE_MODEL

## Ziel

Jede Antwort wird als reproduzierbarer, auditierbarer Verarbeitungspfad gespeichert.

## Mindeststruktur (Beispiel)

```json
{
  "trace_id": "TRACE-20260601121530987654-a1b2c3",
  "timestamp": "2026-05-31T00:00:00+02:00",
  "input": "Was ist 17 mal 38?",
  "language": {
    "detected": "de",
    "confidence": 0.99
  },
  "subject": {
    "detected": "math",
    "confidence": 1.0
  },
  "intent": {
    "detected": "calculate",
    "confidence": 1.0
  },
  "hierarchy_id": "school.math.arithmetic.multiplication",
  "module": {
    "id": "MATH.ARITH.MULTIPLICATION.001",
    "version": "1.0.0"
  },
  "template": {
    "id": "TPL.MATH.MULTIPLICATION.BASIC.001",
    "version": "1.0.0"
  },
  "formula": {
    "id": "MATH.ARITH.MULTIPLICATION.FORMULA.001",
    "version": "1.0.0"
  },
  "slots": {
    "a": 17,
    "b": 38
  },
  "tool_call": {
    "tool": "calculator",
    "operation": "multiply",
    "result": 646
  },
  "output": "17 mal 38 ergibt 646.",
  "status": "success"
}
```

## Pflichtfelder

- `trace_id`, `timestamp`, `trace_schema_version`, `input`, `normalized_input`, `pipeline` oder `mode`, `status`
- erkannte Klassifikation (`language`, `subject`, `intent`)
- aufgeloeste Referenzen (`module`, `template`, `formula`)
- Tool-Ausfuehrung inkl. Ergebnis (falls verwendet)
- finale Ausgabe oder sicherer Abbruchtext
- bei Fehlern: `failed_at`, `safe_shutdown_reason`, `error.code`, `error.message`
- bei begrenzten Claims: `claim_scope`, `verification`, konkrete `steps`/`proof_steps`
- Versionsfelder der beteiligten Komponenten (z. B. `component_versions`)

Format `trace_id`:

- `TRACE-<YYYYmmddHHMMSSffffff>-<6hex>`

## Statuswerte

- `success`
- `safe_shutdown`
- `partial`
- `not_found`
- Legacy-/Kompatibilitaetswerte wie `invalid_input`, `invalid_limit`, `no_match`, `ambiguous`, `simplified`, `unchanged` koennen auf Top-Level-Ergebnissen erhalten bleiben. Der kanonische Trace dazu muss bei Fehlern `status: "safe_shutdown"` setzen.

## Kanonische Wrapper fuer Legacy-Pfade

Core- und Runtime-Pfade liefern `trace` als kanonisches Objekt.

Einige Komponenten hatten historisch `trace` als Liste von Verarbeitungsschritten.
Diese Listen bleiben aus Kompatibilitaetsgruenden als `trace` und `legacy_trace`
erhalten. Der kanonische Audit-Wrapper wird dort zusaetzlich als `trace_meta`
und `canonical_trace` geliefert:

```json
{
  "status": "matched",
  "trace": [
    {"step": "parse_sequence", "status": "ok"}
  ],
  "trace_meta": {
    "trace_id": "TRACE-20260602101603241821-3dd236",
    "timestamp": "2026-06-02T10:16:03+02:00",
    "trace_schema_version": "1.1.0",
    "pipeline": "sequence_pattern",
    "status": "success",
    "steps": [
      {"step": "parse_sequence", "status": "ok"}
    ],
    "claim_scope": "within_checked_pattern_classes_only"
  },
  "canonical_trace": {
    "trace_id": "TRACE-20260602101603241821-3dd236",
    "pipeline": "sequence_pattern",
    "status": "success"
  },
  "legacy_trace": [
    {"step": "parse_sequence", "status": "ok"}
  ]
}
```

Aktuell nutzen `trace_meta`:

- `sequence_pattern`
- `algebra_simplifier`
- `rational_arithmetic`
- `linear_equation_mvp` (inkl. `split`/`extract`)
- `linear_equation_solver_mvp`
- CLI `--sequence` JSON-Ausgaben, inklusive Parsefehlern
- CLI `--simplify` JSON-Ausgaben

## Regeln

- Traces sind unveraenderlich zu behandeln.
- Jeder Trace muss auf konkrete Versionen verweisen.
- Fehlerfaelle duerfen keine Felder still auslassen; stattdessen Fehlerstatus setzen.
- Safe Shutdown im kanonischen Trace muss `status: "safe_shutdown"` setzen.
- Bei Safe Shutdown gilt: `result = null`, `verification.status = not_reached`, `claim_scope = no_claim_safe_shutdown`.

## Interne Helper

Der einheitliche kanonische Vertrag wird zentral in `bruce/trace_schema.py`
bereitgestellt:

- `successful_trace(...)`
- `safe_shutdown_trace(...)`
- `error_trace(...)`
- `verification_trace(...)`
- `mode_trace(...)`
- `build_trace_meta(...)` (kompatibler Wrapper fuer Legacy-`trace_meta`-Pfade)

Damit bleiben Erfolgs-/Fehlerfelder ueber CLI, Runtime und MCP konsistent,
ohne Feldabweichungen zwischen Pfaden.

## Fehlerobjekt (empfohlen)

Bei Fehlern/Safe Shutdown muss ein strukturiertes Fehlerobjekt enthalten sein:

```json
{
  "error": {
    "code": "SUBJECT_UNKNOWN",
    "message": "Fachbereich nicht erkannt."
  }
}
```

Hinweis:

- `error.code` ist das primäre Fehlerfeld.
- `error_code` kann voruebergehend als Legacy-Feld fuer Rueckwaertskompatibilitaet mitgefuehrt werden.
- Empfohlene Legacy-Phase endet am 2026-07-31, danach nur `error.code` nutzen.

## Reparierte Pfade

Der Trace-Vertrag gilt fuer:

- Core-Rechenfragen und Safe-Shutdown-Faelle
- CLI-Standardmodus mit append-only Persistenz
- CLI `--goal-search` mit Trace im JSON und Trace-ID im Textmodus
- CLI `--sequence` mit `trace_meta`, auch bei Parse-/Validierungsfehlern
- CLI `--simplify` mit `trace_meta`
- Runtime-Pipeline fuer Goal Search, inklusive No-Match, Invalid-TaskSpec und Partial
- MCP `solve_raw`, `solve_structured`, `analyze_sequence`, `generate_range`, `optimize_expression`
- MCP-Validierungsfehler als Safe-Shutdown-Trace
- Rewrite-/Simplifier-Pfade mit `rule_id` und `rule_version` in Trace-Schritten
- Known-Solution-Optimizer mit kanonischem Trace und Safe-Shutdown-Trace bei Validierungsfehlern
- Rational-Arithmetic inkl. exakter Potenzen und exakter Wurzeln mit `proof_steps`
- Lineare Gleichungen inkl. Solver-/Extract-/Split-Pfaden mit kanonischem `trace_meta`

Geloeste Migrationsfragen:

- CLI-Spezialmodi persistieren ihre kanonischen Traces append-only und liefern `persisted_trace_path` in JSON.
- Der MCP-Repeated-Addition-Optimizer ist als `mcp_repeated_addition_optimizer` `v1` registriert; die Regel `repeated_addition_to_multiplication` ist ebenfalls `v1`.
- Legacy-Schrittlisten haben nun `legacy_trace`; neue Integrationen koennen direkt `canonical_trace` nutzen.
- `error_code` bleibt nur dort erhalten, wo alte Core-Tests/API-Nutzer es erwarten. Primaer ist weiterhin `error.code`.

## Trace-Index (empfohlen)

Fuer schnelle Suche kann zusaetzlich ein append-only Index gefuehrt werden:

`traces/index.jsonl`

Beispielzeile:

```json
{"trace_id":"TRACE-20260601121530987654-a1b2c3","timestamp":"2026-06-01T12:15:30+02:00","status":"success","module_id":"MATH.ARITH.MULTIPLICATION.001","path":"traces/2026/06/01/TRACE-20260601121530987654-a1b2c3.json"}
```
