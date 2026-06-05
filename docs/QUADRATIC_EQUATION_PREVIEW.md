# Quadratic Equation Preview

## Zweck

Dieses Dokument beschreibt den Quadratic Equation Preview MVP in BRUCE. Der Modus erkennt und klassifiziert einfache quadratische Gleichungskandidaten, loest sie aber nicht.

## Claim Contract

- `result` ist immer `null`.
- Es werden keine Nullstellen berechnet.
- Es wird kein `x = ...` ausgegeben.
- `verification.status` ist bei erkannten Kandidaten `preview_not_solved`.
- `claim_scope` ist `quadratic_equation_preview_no_solution_claim`.
- Fehler verwenden `claim_scope = no_claim_safe_shutdown`.
- `solver_contract.status` ist `inactive_preview_only`.
- `solver_contract.solution_claims_allowed` ist `false`.

## Scope

Unterstuetzt:

- Genau ein Gleichheitszeichen.
- Genau die Variable `x`.
- Explizite quadratische Terme wie `x^2` und `x**2`.
- Formen wie `ax^2 + bx + c = 0`.
- Implizite Multiplikation fuer Koeffizienten wie `2x^2` und `3x`.
- Standardform `a*x^2 + b*x + c = 0`.
- Klassifikation als `quadratic_candidate` oder `not_quadratic`.
- Diskriminanten-Preview `b^2 - 4*a*c` als exakter rationaler Wert plus Kategorie `positive`, `zero` oder `negative`.

Beispiele:

```text
x^2 = 4
x**2 + 3*x + 2 = 0
2*x^2 + 3*x + 1 = 0
2x^2 + 3x + 1 = 0
```

## Nicht-Scope

- Keine Loesung quadratischer Gleichungen.
- Keine Mitternachtsformel.
- Keine Ableitung von Nullstellen aus der Diskriminante.
- Keine Faktorisierung.
- Keine Expansion faktorisierter Formen.
- Keine Gleichungssysteme.
- Keine Funktionen.
- Kein CAS.

Bewusst unsupported:

```text
(x + 1)(x - 1) = 0
x*x = 4
(x + 1)^2 = 0
x^3 = 1
1/x = 2
sqrt(x) = 2
x^2 + y = 0
```

## Ergebnisstruktur

```json
{
  "status": "recognized",
  "mode": "quadratic_equation_preview_mvp",
  "input": "2x^2 + 3x + 1 = 0",
  "normalized_input": "2x^2 + 3x + 1 = 0",
  "prepared_text": "2*x^2+3*x+1 = 0",
  "canonical_text": "2*x^2 + 3*x + 1 = 0",
  "variable": "x",
  "degree": 2,
  "classification": "quadratic_candidate",
  "standard_form": {
    "a": {"type": "rational", "text": "2"},
    "b": {"type": "rational", "text": "3"},
    "c": {"type": "rational", "text": "1"},
    "text": "2*x^2 + 3*x + 1 = 0"
  },
  "discriminant_preview": {
    "formula": "b^2 - 4*a*c",
    "value": {"type": "rational", "text": "1"},
    "classification": "positive",
    "note": "discriminant preview only; roots are not computed"
  },
  "solver_contract": {
    "status": "inactive_preview_only",
    "document": "docs/QUADRATIC_SOLVER_CONTRACT.md",
    "solution_claims_allowed": false,
    "verification_required": "verified_by_substitution"
  },
  "result": null,
  "verification": {"status": "preview_not_solved"},
  "claim_scope": "quadratic_equation_preview_no_solution_claim"
}
```

## CLI

```bash
python3 -m bruce "2x^2 + 3x + 1 = 0" --quadratic-preview
python3 -m bruce "2x^2 + 3x + 1 = 0" --quadratic-preview --output-format json
python3 -m bruce "x^2 - 4 = 0" --quadratic-solve
```

## MCP

MCP meldet `quadratic_equation_preview` und `quadratic_equation_solver` in `bruce_capabilities()` und stellt `bruce_preview_quadratic_equation` sowie `bruce_solve_quadratic_equation` bereit.

## Benchmark

Eine kleine Fallliste steht in [QUADRATIC_EQUATION_BENCHMARK](QUADRATIC_EQUATION_BENCHMARK.md).

## Solver Contract

Der spaetere Solver-Vertrag steht in [QUADRATIC_SOLVER_CONTRACT](QUADRATIC_SOLVER_CONTRACT.md). Erst wenn dieser Vertrag implementiert, getestet und mit einem neuen Claim Scope aktiviert ist, duerfen Nullstellen behauptet werden.
