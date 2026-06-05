# Quadratic Equation Benchmark

Diese Liste dokumentiert, was der Quadratic Equation Preview MVP erkennt, klassifiziert oder bewusst ablehnt und welche Faelle der Quadratic Solver MVP exakt loest. Preview-Faelle enthalten keine Loesungen und keine Nullstellen-Claims. Solver-Faelle enthalten nur exakt verifizierte rationale Nullstellen.

## Level 1: einfache x^2-Kandidaten

| # | Eingabe | Erwartung |
|---|---|---|
| 1 | `x^2 = 0` | `quadratic_candidate`, Diskriminante `0` |
| 2 | `x^2 = 4` | `quadratic_candidate`, Diskriminante `16` |
| 3 | `x^2 + 1 = 0` | `quadratic_candidate`, Diskriminante `-4` |
| 4 | `x**2 + 3*x + 2 = 0` | `quadratic_candidate`, Diskriminante `1` |
| 5 | `-x^2 + 1 = 0` | `quadratic_candidate`, Diskriminante `4` |

## Level 2: ax^2 + bx + c

| # | Eingabe | Erwartung |
|---|---|---|
| 6 | `2*x^2 + 3*x + 1 = 0` | `quadratic_candidate`, Standardform `2*x^2 + 3*x + 1 = 0` |
| 7 | `3*x^2 - 6*x + 3 = 0` | `quadratic_candidate`, Diskriminante `0` |
| 8 | `4*x^2 + 4*x + 4 = 0` | `quadratic_candidate`, Diskriminante `-48` |
| 9 | `1/2*x^2 + x + 1/2 = 0` | `quadratic_candidate`, Diskriminante `0` |
| 10 | `0.5*x^2 + x + 0.5 = 0` | `quadratic_candidate`, Diskriminante `0` |

## Level 3: implizite Koeffizienten

| # | Eingabe | Erwartung |
|---|---|---|
| 11 | `2x^2 + 3x + 1 = 0` | `quadratic_candidate` |
| 12 | `5x^2 - 10x + 5 = 0` | `quadratic_candidate`, Diskriminante `0` |
| 13 | `-2x^2 + 4x - 2 = 0` | `quadratic_candidate`, Diskriminante `0` |
| 14 | `.5x^2 + x + .5 = 0` | `quadratic_candidate`, Diskriminante `0` |
| 15 | `2x^2 = 8` | `quadratic_candidate`, Standardform `2*x^2 - 8 = 0` |

## Level 4: nicht-quadratische, aber parsebare Eingaben

| # | Eingabe | Erwartung |
|---|---|---|
| 16 | `x + 1 = 2` | `not_quadratic`, Grad `1` |
| 17 | `2*x + 3 = 7` | `not_quadratic`, Grad `1` |
| 18 | `5 = 5` | `invalid_input` wegen fehlendem `x` |
| 19 | `0*x + 1 = 1` | `not_quadratic`, Grad `0` |
| 20 | `x - x = 0` | `not_quadratic`, Grad `0` |

## Level 5: bewusst unsupported

| # | Eingabe | Erwartung |
|---|---|---|
| 21 | `(x + 1)(x - 1) = 0` | `unsupported_expression` |
| 22 | `x*x = 4` | `unsupported_expression` |
| 23 | `(x + 1)^2 = 0` | `unsupported_expression` |
| 24 | `x^3 = 1` | `unsupported_expression` |
| 25 | `1/x = 2` | `unsupported_expression` |
| 26 | `sqrt(x) = 2` | `unsupported_expression` |
| 27 | `sin(x) = 0` | `unsupported_expression` |
| 28 | `x^2 + y = 0` | `unsupported_expression` |
| 29 | `x^2 = y` | `unsupported_expression` |
| 30 | `x^2 = 1 = 2` | `invalid_input` |

## Claim Contract

Preview:

- `result` bleibt immer `null`.
- `verification.status` ist bei Preview-Erfolg `preview_not_solved`.
- `claim_scope` ist bei Preview-Erfolg `quadratic_equation_preview_no_solution_claim`.
- Unsupported Input bleibt `claim_scope = no_claim_safe_shutdown`.
- Die Diskriminante darf als Preview klassifiziert werden; daraus werden keine Nullstellen abgeleitet.
- `solver_contract.status` bleibt `inactive_preview_only`.
- `solver_contract.solution_claims_allowed` bleibt `false`.

Solver:

- Rationale Nullstellen duerfen nur bei `status = solved` ausgegeben werden.
- Jede ausgegebene Nullstelle muss `verification.status = verified_by_substitution` haben.
- Der Claim Scope fuer geloeste Solver-Faelle ist `quadratic_equation_solver_mvp`.
- Irrationale oder komplexe Faelle bleiben `unsupported_solution_type`, `result = null`, `claim_scope = no_claim_safe_shutdown`.
- Unsupported Input bleibt `claim_scope = no_claim_safe_shutdown`.

## Level 6: Solver, rationale Nullstellen

| # | Eingabe | Erwartung |
|---|---|---|
| 31 | `x^2 - 4 = 0` | `solved`, `two_real_roots`, `[-2, 2]` |
| 32 | `x^2 + 2*x + 1 = 0` | `solved`, `one_repeated_real_root`, `[-1]` |
| 33 | `2*x^2 + 3*x + 1 = 0` | `solved`, `two_real_roots`, `[-1, -1/2]` |
| 34 | `3*x^2 - 6*x + 3 = 0` | `solved`, `one_repeated_real_root`, `[1]` |
| 35 | `2x^2 = 8` | `solved`, `two_real_roots`, `[-2, 2]` |
| 36 | `1/2*x^2 + x + 1/2 = 0` | `solved`, `one_repeated_real_root`, `[-1]` |

## Level 7: Solver, bewusst nicht geloeste Loesungstypen

| # | Eingabe | Erwartung |
|---|---|---|
| 37 | `x^2 - 2 = 0` | `unsupported_solution_type`, irrational, `result = null` |
| 38 | `2*x^2 - 3 = 0` | `unsupported_solution_type`, irrational, `result = null` |
| 39 | `x^2 + 1 = 0` | `unsupported_solution_type`, negative Diskriminante, `result = null` |
| 40 | `4*x^2 + 4*x + 4 = 0` | `unsupported_solution_type`, negative Diskriminante, `result = null` |

## Level 8: Solver, nicht-quadratisch oder unsupported

| # | Eingabe | Erwartung |
|---|---|---|
| 41 | `x + 1 = 2` | `not_quadratic`, `result = null`, `claim_scope = no_claim_safe_shutdown` |
| 42 | `(x + 1)(x - 1) = 0` | `unsupported_expression`, `result = null`, `claim_scope = no_claim_safe_shutdown` |
| 43 | `x*x = 4` | `unsupported_expression`, `result = null`, `claim_scope = no_claim_safe_shutdown` |
| 44 | `sqrt(x) = 2` | `unsupported_expression`, `result = null`, `claim_scope = no_claim_safe_shutdown` |

## Solver Contract

Der Solver ist separat in [QUADRATIC_SOLVER_CONTRACT](QUADRATIC_SOLVER_CONTRACT.md) geregelt. Dieser Benchmark unterscheidet Preview-Regressionen ohne Nullstellen-Claims und Solver-Regressionen mit exakt verifizierten rationalen Nullstellen.
