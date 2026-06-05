# TASK_SPEC

## Was ist eine TaskSpec?

TaskSpec ist ein internes, deterministisches Aufgabenformat fuer BRUCE.
Sie beschreibt eine Aufgabe strukturiert als Datenobjekt statt als freie Sprache.

## Warum braucht BRUCE sie?

Die TaskSpec ist die geplante Grenze zwischen Sprache und Ausfuehrung:

`Raw User Input -> Language Adapter -> TaskSpec Candidate -> TaskSpec Validator -> Solver`

Damit bleibt BRUCE auditierbar und deterministisch.

## Was ist in diesem PR enthalten?

- `bruce/task_spec.py` mit deterministischer Validierung
- Validierung fuer `subject=math` + `intent=goal_search`
- klare Fehlercodes
- normalisiertes Ergebnisobjekt (`status`, `normalized_task_spec`, `errors`)
- Tests fuer gueltige/ungueltige TaskSpecs

## Was ist ausdruecklich noch nicht enthalten?

- kein Language Adapter
- kein Goal-Search-Solver
- keine Umstellung der bestehenden Mathe-Pipeline auf TaskSpec
- keine neue CLI-Syntax
- keine DB, kein LLM, keine Embeddings

## Beispiel gueltige TaskSpec

```json
{
  "subject": "math",
  "intent": "goal_search",
  "start": 1,
  "target": 15,
  "allowed_operations": ["add", "subtract", "multiply", "divide"],
  "max_steps": 10,
  "constraints": {
    "integer_only": true,
    "allow_negative": false
  }
}
```

## Beispiel ungueltige TaskSpec

```json
{
  "subject": "math",
  "intent": "goal_search",
  "target": 15,
  "max_steps": 10
}
```

Fehler: `start` fehlt (`TASK_SPEC_MISSING_FIELD`).

## Fehlercodes

- `TASK_SPEC_NOT_OBJECT`
- `TASK_SPEC_MISSING_FIELD`
- `TASK_SPEC_UNKNOWN_SUBJECT`
- `TASK_SPEC_UNKNOWN_INTENT`
- `TASK_SPEC_UNSUPPORTED_COMBINATION`
- `TASK_SPEC_INVALID_NUMBER`
- `TASK_SPEC_INVALID_LIMIT`
- `TASK_SPEC_INVALID_OPERATION`
- `TASK_SPEC_INVALID_CONSTRAINT`

## Verhaeltnis zu Language Adapter

Der Language Adapter folgt spaeter.
Dieser PR bereitet nur die strukturierte, validierbare Zielreprasentation vor.

## Verhaeltnis zu Solver

Der Solver folgt spaeter.
In diesem Stand wird `goal_search` nicht geloest, sondern nur als TaskSpec geprueft.

## Verhaeltnis zu Trace und Safe Shutdown

Optional kann die Validierung als separater Trace-Block abgelegt werden, z. B.:

```json
{
  "task_spec_validation": {
    "status": "ok",
    "errors": []
  }
}
```

Falls eine TaskSpec spaeter ungueltig ist, ist der vorgesehene Abbruch:

```json
{
  "status": "safe_shutdown",
  "failed_at": "task_spec_validation",
  "safe_shutdown_reason": "TASK_SPEC_INVALID"
}
```

Dieser PR integriert diesen Abbruch bewusst noch nicht in die Runtime-Pipeline.
