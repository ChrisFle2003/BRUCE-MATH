# LANGUAGE_ADAPTER

## Was ist der Language Adapter?

Der Language Adapter ist eine deterministische Vorstufe, die rohe Nutzereingaben in TaskSpec-Kandidaten ueberfuehrt.

Pipeline in diesem MVP:

`Raw User Input -> Language Adapter -> TaskSpec Candidate -> TaskSpec Validator -> Result`

## Warum ist er nicht der Solver?

Der Adapter erzeugt nur Kandidaten und fuehrt keine Suche/Loesung aus.

## Warum ist er kein LLM?

Es werden ausschliesslich deterministische Regeln (Normalisierung + Regex-Patterns) verwendet.
Keine Embeddings, kein probabilistisches Modell, keine freie Generierung.

## Welche Eingaben unterstuetzt der MVP?

Deutsch, Scope: `math.goal_search` als TaskSpec-Kandidat.

Unterstuetzte Formulierungen:

- `rechne mir so lange bis ich 15 bei 1 habe`
- `rechne von 1 bis 15`
- `finde einen rechenweg von 1 zu 15`
- `wie komme ich rechnerisch von 1 auf 15`
- `starte bei 1 und erreiche 15`
- `von 1 auf 15 rechnen`

Default fuer `max_steps`: `10`.

## Welche Eingaben werden bewusst nicht unterstuetzt?

- allgemeine freie Sprache
- englische freie Sprache
- Solver-Aufgaben/Optimierung
- Physik/Chemie/andere Fachbereiche
- mehrdeutige Mehrziel-Eingaben

## Ergebnisobjekt

Beispiel `matched`:

```json
{
  "status": "matched",
  "language": "de",
  "pattern_id": "DE.MATH.GOAL_SEARCH.002",
  "task_spec_candidate": {
    "subject": "math",
    "intent": "goal_search",
    "start": 1,
    "target": 15,
    "max_steps": 10
  },
  "task_spec_validation": {
    "status": "ok",
    "normalized_task_spec": {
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
    },
    "errors": []
  },
  "errors": []
}
```

## Wie wird TaskSpec-Validation verwendet?

Jeder erzeugte Kandidat wird sofort mit `validate_task_spec(...)` geprueft.
Nur bei `validation.status == "ok"` wird `status = "matched"` zurueckgegeben.

## Fehlercodes

- `LANGUAGE_ADAPTER_NO_MATCH`
- `LANGUAGE_ADAPTER_AMBIGUOUS_INPUT`
- `LANGUAGE_ADAPTER_INVALID_NUMBER`
- `LANGUAGE_ADAPTER_TASK_SPEC_INVALID`
- `LANGUAGE_ADAPTER_UNSUPPORTED_LANGUAGE`

## Wie passt das zu Trace?

Optional steht `build_language_adapter_trace(...)` zur Verfuegung, um einen spaeteren Trace-Block vorzubereiten.

## Was kommt spaeter?

- Language Adapter kann um weitere deterministische Pattern erweitert werden.
- Solver wird spaeter separat eingefuehrt.
- Runtime-Routing ueber Adapter ist in diesem PR bewusst nicht enthalten.

Wichtig:

Der Goal-Search-Solver wurde bewusst noch nicht gebaut.
Der Language Adapter erzeugt nur TaskSpec-Kandidaten.
