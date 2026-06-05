# GOAL_SEARCH_SOLVER

## Kernregel

BRUCE behauptet nicht nur eine Loesung.
BRUCE dokumentiert den geprueften Suchraum innerhalb definierter Grenzen.

Kurzform: `No Search Trace -> No Solution Claim`.

## Ziel

Der Solver verarbeitet validierte `math.goal_search`-TaskSpecs deterministisch.

## API

```python
solve_goal_search(task_spec, solver_options=None)
```

`solver_options` unterstuetzt:

- `solution_policy`: `first|shortest|all|time_limited`
- `max_solutions`: hartes Loesungslimit
- `max_steps`: optionale Ueberschreibung der TaskSpec-Tiefe
- `max_visited_states`: hartes Zustandslimit
- `time_limit_seconds`: hartes Zeitlimit

Alias:

- `all -> all_within_limits`

## Policies

- `first`: erster gefundener Weg
- `shortest`: kuerzester gefundener Weg (BFS, deterministische Reihenfolge)
- `all_within_limits`: alle gefundenen Wege innerhalb gesetzter Grenzen
- `time_limited`: wie Enumeration, aber mit Zeitlimit-Abbruch

## Suchgrenzen

- kanonische Operationsreihenfolge: `add`, `subtract`, `multiply`, `divide`
- Operand-Raum: `1..max(abs(start), abs(target), abs(target-start), 1)`
- `max_steps`, `max_solutions`, `max_visited_states`, `time_limit_seconds`

Wichtig:

BRUCE behauptet keine absolute Vollstaendigkeit ausserhalb gesetzter Grenzen.
Es wird nur dokumentiert: alle gefundenen Wege innerhalb der Grenzen.

## Ergebnisfelder

Der Solver liefert u. a.:

- `status`: `success|not_found|partial|error`
- `reason`
- `solution_policy`
- `complete`
- `solutions`, `solutions_found`
- kompatible Felder: `steps`, `result`, `steps_used` (erste gefundene Loesung)
- `max_steps`, `max_solutions`, `max_visited_states`, `operand_limit`
- `visited_states`, `expanded_paths`, `pruned_paths`, `pruning_summary`

## Reasons

- `NO_SOLUTION_WITHIN_LIMITS`
- `MAX_SOLUTIONS_REACHED`
- `SEARCH_TIME_LIMIT_REACHED`
- `SEARCH_VISITED_STATE_LIMIT_REACHED`
- `TASK_SPEC_INVALID`
- `UNSUPPORTED_SOLUTION_POLICY`

## Pruning Summary

`pruning_summary` dokumentiert mindestens:

- `MAX_STEPS_REACHED`
- `STATE_ALREADY_VISITED`
- `NEGATIVE_STATE_NOT_ALLOWED`
- `NON_INTEGER_DIVISION_SKIPPED`

Zusatzwerte:

- `DIVISION_BY_ZERO_SKIPPED`
- `MAX_SOLUTIONS_REACHED`
- `SEARCH_TIME_LIMIT_REACHED`
- `SEARCH_VISITED_STATE_LIMIT_REACHED`
- `NO_OPERATIONAL_EFFECT_SKIPPED` (`*1`, `/1`)

## Vollstaendigkeitsregel

- `complete=true`: Suche innerhalb gesetzter Grenzen abgeschlossen
- `complete=false`: Abbruch durch Limit/Zeit, Ergebnis unvollstaendig

## Nicht im Scope

- kein BTC-/ECDLP-Solver
- kein allgemeiner Mathematikbeweiser
- kein LLM
