# Linear Equation Benchmark

Diese Liste dokumentiert den aktuellen BRUCE Linear Equation Solver MVP. Sie ist kein CAS-Benchmark: sie zeigt lineare Faelle, Solution-Set-Faelle und bewusst abgelehnte nichtlineare Eingaben.

## Level 1: x plus/minus Konstante

| # | Eingabe | Erwartung |
|---|---|---|
| 1 | `x + 1 = 4` | `x = 3` |
| 2 | `x + 3 = 7` | `x = 4` |
| 3 | `x + 10 = 0` | `x = -10` |
| 4 | `x - 1 = 4` | `x = 5` |
| 5 | `x - 5 = 2` | `x = 7` |
| 6 | `x - 8 = -3` | `x = 5` |

## Level 2: ax und ax + b

| # | Eingabe | Erwartung |
|---|---|---|
| 7 | `2*x = 10` | `x = 5` |
| 8 | `3*x = 12` | `x = 4` |
| 9 | `-2*x = 8` | `x = -4` |
| 10 | `2*x + 3 = 7` | `x = 2` |
| 11 | `5*x - 4 = 11` | `x = 3` |
| 12 | `-2x + 4 = 0` | `x = 2` |
| 13 | `2x - x = 5` | `x = 5` |

## Level 3: Variable auf beiden Seiten

| # | Eingabe | Erwartung |
|---|---|---|
| 14 | `3*x - 5 = x + 7` | `x = 6` |
| 15 | `4*x + 1 = 2*x + 9` | `x = 4` |
| 16 | `x + 9 = 3*x + 1` | `x = 4` |
| 17 | `7*x - 2 = 5*x + 10` | `x = 6` |
| 18 | `2*x + x = 9` | `x = 3` |
| 19 | `x + x = 4` | `x = 2` |

## Level 4: Brueche und Dezimalzahlen

| # | Eingabe | Erwartung |
|---|---|---|
| 20 | `1/2*x + 1/3 = 5/6` | `x = 1` |
| 21 | `x - 1/2 = 3/2` | `x = 2` |
| 22 | `x/2 + 1 = 3` | `x = 4` |
| 23 | `(x + 2)/2 = 3` | `x = 4` |
| 24 | `0.5*x + 1 = 2` | `x = 2` |
| 25 | `1.5*x = 3` | `x = 2` |
| 26 | `x/3 = 2` | `x = 6` |

## Level 5: Klammern und implizite Multiplikation

| # | Eingabe | Erwartung |
|---|---|---|
| 27 | `2x + 3 = 7` | `x = 2` |
| 28 | `2(x + 3) = 10` | `x = 2` |
| 29 | `3(x - 2) = 6` | `x = 4` |
| 30 | `2(x + 1) = 8` | `x = 3` |
| 31 | `4(x - 1) = 2x + 6` | `x = 5` |
| 32 | `-(x + 1) = -3` | `x = 2` |

## Level 6: no_solution und infinite_solutions

| # | Eingabe | Erwartung |
|---|---|---|
| 33 | `x + 1 = x + 2` | `no_solution` |
| 34 | `x + 1 = x + 1` | `infinite_solutions` |
| 35 | `0*x + 1 = 1` | `infinite_solutions` |
| 36 | `0*x + 1 = 2` | `no_solution` |
| 37 | `2(x + 1) = 2x + 2` | `infinite_solutions` |
| 38 | `2(x + 1) = 2x + 3` | `no_solution` |

## Level 7: bewusst unsupported nichtlinear

| # | Eingabe | Erwartung |
|---|---|---|
| 39 | `x(x + 1) = 2` | `unsupported_expression` |
| 40 | `(x + 1)(x - 1) = 0` | `unsupported_expression` |
| 41 | `2x(x + 1) = 0` | `unsupported_expression` |
| 42 | `x^2 = 4` | `unsupported_expression` |
| 43 | `x**2 = 4` | `unsupported_expression` |
| 44 | `2^x = 8` | `unsupported_expression` |
| 45 | `1/(x + 1) = 2` | `unsupported_expression` |
| 46 | `x/(x + 1) = 2` | `unsupported_expression` |
| 47 | `sqrt(x) = 2` | `unsupported_expression` |
| 48 | `sin(x) = 0` | `unsupported_expression` |
| 49 | `x + y = 2` | `unsupported_expression` |
| 50 | `x = y` | `unsupported_expression` |

## Claim Contract

- `solved` ist nur gueltig mit `verification.status = verified_by_substitution`.
- `no_solution` und `infinite_solutions` geben kein einzelnes `x = ...` aus.
- Unsupported Input bleibt `claim_scope = no_claim_safe_shutdown`.
- Es werden keine quadratischen Gleichungen, Gleichungssysteme, Funktionen oder Potenzen geloest.
