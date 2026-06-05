# RUNTIME_PIPELINE

## Zweck

Die Runtime-Pipeline verbindet deterministisch:

`Text -> Language Adapter -> TaskSpec Validation -> Goal Search Solver`

## API

```python
process_goal_search_text(text, solver_options=None)
```

## Eingangsvalidierung

Nicht-String-Input fuehrt nicht zum Crash.

Rueckgabe:

- `status = safe_shutdown`
- `trace.failed_at = input_validation`
- `trace.safe_shutdown_reason = RUNTIME_PIPELINE_INVALID_INPUT`
- kein Adapter-/Solver-Aufruf

Nicht-Objekt-`solver_options` fuehrt ebenfalls nicht zum Crash.

Rueckgabe:

- `status = safe_shutdown`
- `trace.failed_at = solver_options_validation`
- `trace.safe_shutdown_reason = RUNTIME_PIPELINE_INVALID_OPTIONS`
- `trace.error.code = RUNTIME_PIPELINE_INVALID_OPTIONS`
- `trace.claim_scope = no_claim_safe_shutdown`
- `trace.verification.status = not_reached`

## Solver-Optionen

`solver_options` wird bis in den Solver durchgereicht:

- `solution_policy`
- `max_solutions`
- `max_steps`
- `max_visited_states`
- `time_limit_seconds`

## Statusmodell

- `success`: mindestens eine Loesung gefunden
- `not_found`: keine Loesung innerhalb der Grenzen
- `partial`: Suche durch Limit/Zeit gestoppt, unvollstaendig
- `safe_shutdown`: sichere Pipeline-Abbruchpfade

## Trace-Felder

`trace.goal_search_solver` enthaelt:

- `status`
- `solution_policy`
- `solutions_found`
- `complete`
- `steps_used`
- `visited_states`
- `reason`

## Sicherheitsaussage

BRUCE dokumentiert gefundene Wege nur innerhalb der gesetzten Grenzen.
Es gibt keinen Vollstaendigkeits-Claim ausserhalb dieser Grenzen.

## Nicht im Scope

- keine DB
- kein Webframework
- kein LLM
- kein BTC-/ECDLP-Solver
- kein allgemeiner Mathematikbeweiser
