# KNOWN_SOLUTION_OPTIMIZER

## Zweck

Der Known Solution Optimizer nimmt einen bekannten Loesungsweg und prueft,
ob innerhalb expliziter Rewrite-Regeln ein kuerzerer Weg gefunden werden kann.

BRUCE optimiert keine Wahrheit.
BRUCE optimiert nur validierbare Darstellungen innerhalb explizit gegebener Regeln.

No Verifier -> No Optimization Claim.

## Was wird optimiert?

- bekannte Schrittkette von `start` nach `target`
- Ziel im MVP: `minimize_steps`

## Was wird nicht optimiert?

- keine mathematische Wahrheit ausserhalb gegebener Regeln
- kein allgemeiner Beweiser
- kein Poincare-Solver
- kein BTC-/ECDLP-Solver
- kein LLM

## KnownSolutionSpec

Minimalfelder:

- `subject = "math"`
- `intent = "known_solution_optimization"`
- `problem_id`
- `start`
- `target`
- `known_solution` (Liste mit `from`, `to`, `rule`)
- `rewrite_rules` (Liste mit `rule_id`, `from`, `to`)
- `optimization_goal = "minimize_steps"`
- `limits` (optional, sonst Defaults)

## RewriteRule

Eine RewriteRule ist eine gerichtete Kante im Regelgraph:

`from -> to`

Ein Optimierungsschritt ist nur gueltig, wenn genau diese Kante existiert.

## Validierung

Validiert wird deterministisch:

- Spec ist Objekt
- Pflichtfelder vorhanden
- subject/intent/goal unterstuetzt
- known_solution/rewrite_rules strukturell gueltig
- bekannte Kette fuehrt von `start` zu `target`
- jede in known_solution verwendete Regel existiert und passt zu `from/to`
- Limits sind positiv, ganzzahlig und innerhalb harter Obergrenzen

## Optimierungsstrategie

- Graphaufbau aus `rewrite_rules`
- BFS fuer kuerzesten Pfad nach Schrittanzahl
- harte Grenzen: `max_steps`, `max_paths`, `max_visited_states`

## Kostenfunktion

MVP-Kosten:

- `cost.steps = number_of_edges`

## Statuswerte

- `improved`
- `no_improvement`
- `not_found`
- `partial`
- `error`

## claim_scope

`claim_scope = within_provided_rules_only` bedeutet:

Der Claim gilt nur innerhalb der explizit gegebenen Rewrite-Regeln,
nicht als allgemeiner mathematischer Beweis.

## Bezug zu Poincare

Die Poincare-Vermutung ist in diesem Stand kein Zielproblem.
Spaeter koennte sie als Proof-Map modelliert werden, wenn formale
Verifikation und Fachmodule vorhanden sind.
Dieser PR liefert nur ein Toy-Fundament fuer kontrollierte Pfadoptimierung.
