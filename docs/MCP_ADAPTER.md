# MCP Adapter

Der MCP-Adapter ist eine aeussere Schicht um BRUCE-Core.
Er vermischt keine LLM-Logik mit der deterministischen Mathe-Pipeline.

Leitsatz:

```text
Codex formuliert.
BRUCE rechnet.
Codex erklaert.
```

Strenge Regeln:

- No BRUCE Trace -> No Math Claim.
- No Silent Override.
- Trace Every Claim.
- Safe Shutdown bei Unsicherheit.

## Architekturgrenze

Codex, GPT oder Ollama duerfen Nutzersprache verstehen, bereinigen und in eine
BRUCE-kompatible Anfrage umformen. Sie duerfen keine mathematische Wahrheit
festlegen.

Die MCP-Schicht ist intern aufgeteilt:

- `bruce/mcp/tools.py` enthaelt die Tool-Handler
- `bruce/mcp/schemas.py` enthaelt strikte Payload-Validierung
- `bruce/mcp/trace_access.py` enthaelt Trace-Lookup/Sanitizing und invalid_request-Safe-Shutdown
- `bruce/mcp/adapter.py` exportiert die stabile Public API
- `bruce/mcp_adapter.py` bleibt als Rueckwaertskompatibilitaets-Wrapper erhalten

Alle Rechenpfade rufen weiterhin BRUCE-Solver auf (`BruceCore.process(...)`,
Rational/Linear/Quadratic-Module). Ergebnis, Status und Trace kommen
ausschliesslich von BRUCE.

## Input Normalizer

Eine von Codex vorbereitete Anfrage kann so aussehen:

```json
{
  "original_user_query": "Kannst du mir 17 mal 38 loesen und erklaeren?",
  "task_type": "arithmetic",
  "normalized_expression": "17 * 38",
  "operation_hint": "multiplication",
  "language": "de",
  "requested_output": "explanation",
  "decimal_style": "auto",
  "persist_trace": true
}
```

Wichtig:

- `normalized_expression` ist der primaere Recheneingang fuer BRUCE.
- `operation_hint` ist nur Kontext. BRUCE validiert und entscheidet die
  tatsaechliche Operation selbst.
- `original_user_query` wird nur im Trace-Kontext gespeichert.

## Tool-Funktionen

Die MVP-Funktionen sind dependency-freie Python-Handler. Der stdio-Server unter
`bruce/mcp_server.py` registriert diese Funktionen als MCP-Tools.

Start:

```bash
python3 -m bruce.mcp_server --trace-root traces
```

Installierte Script-Variante:

```bash
bruce-mcp --trace-root traces
```

### `bruce_health`

Prueft, ob der Adapter und BRUCE importierbar sind.

### `bruce_capabilities`

Gibt die aktuell sicheren BRUCE-Faehigkeiten zurueck.

### `bruce_solve_raw`

Input:

```json
{
  "query": "Was ist 17 mal 38?",
  "decimal_style": "auto",
  "persist_trace": true
}
```

Verhalten:

- ruft `BruceCore.process(query)` auf
- persistiert den BRUCE-Trace append-only, wenn `persist_trace=true`
- erzeugt keine eigene Erklaerung und kein eigenes Ergebnis

### `bruce_solve_structured`

Input:

```json
{
  "original_user_query": "Kannst du mir 17 mal 38 loesen und erklaeren?",
  "task_type": "arithmetic",
  "normalized_expression": "17 * 38",
  "operation_hint": "multiplication",
  "language": "de",
  "requested_output": "explanation",
  "decimal_style": "auto",
  "persist_trace": true
}
```

Verhalten:

- validiert die Struktur strikt
- nutzt `normalized_expression` als primaeren BRUCE-Eingang
- speichert Codex-Kontext unter `trace["mcp_request_context"]`
- gibt `explanation_payload` nur aus BRUCE-Trace-Feldern plus Request-Kontext zurueck

Wenn BRUCE `safe_shutdown` meldet, bleibt `result` leer. Die erklaerende Schicht
darf dann kein eigenes Rechenergebnis erfinden.

### `bruce_preview_quadratic_equation`

Input:

```json
{
  "expression": "2x^2 + 3x + 1 = 0",
  "persist_trace": true
}
```

Verhalten:

- erkennt quadratische Kandidaten
- erzeugt Standardform und Diskriminanten-Preview
- loest nicht und gibt `result = null` zurueck
- nutzt `claim_scope = quadratic_equation_preview_no_solution_claim`

### `bruce_solve_quadratic_equation`

Input:

```json
{
  "expression": "x^2 - 4 = 0",
  "persist_trace": true
}
```

Verhalten:

- loest nur exakt rationale Nullstellen
- verifiziert jede behauptete Nullstelle durch Einsetzen
- nutzt bei Erfolg `claim_scope = quadratic_equation_solver_mvp`
- gibt bei irrationalen oder komplexen Faellen `unsupported_solution_type`, `result = null` und `claim_scope = no_claim_safe_shutdown` zurueck

### `bruce_analyze_sequence`

Analysiert Zahlenfolgen nur innerhalb der unterstuetzten Musterklassen.
Die Antwort enthaelt `trace_id` und einen kanonischen `trace`. Die detaillierte
Komponentenanalyse bleibt unter `analysis` erhalten; deren Legacy-Schritttrace
liegt weiterhin in `analysis.trace`, der kanonische Wrapper in `analysis.trace_meta`.
Neue Clients koennen `analysis.canonical_trace` verwenden; `analysis.legacy_trace`
enthaelt die historische Schritteliste.

### `bruce_generate_range`

Generiert begrenzte Integer-Ranges. Erfolgsantworten enthalten `trace_id` und
`trace` mit `limits`, `result`, `verification` und `claim_scope`.

### `bruce_optimize_expression`

Optimiert aktuell nur wiederholte Addition zu Multiplikation. Erfolgsantworten
enthalten `trace_id` und `trace` mit `rule_id`, `rule_version`, `applied_rules`,
`component_versions`, `result` und `claim_scope`. Der Optimizer ist als
`mcp_repeated_addition_optimizer` `v1` registriert; die Regel
`repeated_addition_to_multiplication` ist `v1`. Das fruehere Detailobjekt bleibt
als `legacy_trace` erhalten.

## Validierungsfehler

Alle MCP-Validierungsfehler behalten den Antwortstatus `invalid_request`, liefern
aber keinen trace-losen Fehler mehr. Stattdessen enthalten sie:

- `trace_id`
- `trace.status: "safe_shutdown"`
- `trace.failed_at: "payload_validation"`
- `trace.safe_shutdown_reason: "MCP_INVALID_REQUEST"`
- `trace.error.code` und `trace.error.message`

Der kanonische Fehlertrace enthaelt zusaetzlich:

- `trace.claim_scope = no_claim_safe_shutdown`
- `trace.verification.status = not_reached`
- `trace.result = null`

### `bruce_get_trace`

Input:

```json
{
  "trace_id": "TRACE-..."
}
```

Der Adapter liest nur Dateien innerhalb von `trace_root`.

### `bruce_list_traces`

Input:

```json
{
  "status": "success",
  "limit": 20
}
```

`limit` wird strikt validiert und ist auf maximal `100` begrenzt.

## Erklaerungsregel fuer Codex/GPT/Ollama

Eine erklaerende Schicht darf nur behaupten, was im Tool-Resultat steht:

- `status`
- `result`
- `result_text`
- `trace_id`
- `trace.operation`
- `trace.slots`
- `trace.module`
- `trace.formula`
- `trace.verification`

Wenn `trace` fehlt oder `status != "success"` ist, darf keine mathematische
Ergebnisbehauptung gemacht werden.
