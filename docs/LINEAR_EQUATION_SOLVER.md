# Linear Equation Solver

## Zweck

Dieses Dokument beschreibt den deterministischen Linear-Equation-Solver-MVP in BRUCE. Der Solver ist aktiv, aber bewusst klein: Er loest nur einfache lineare Gleichungen mit genau einer Variable `x` und exakten rationalen Koeffizienten.

## MVP-Scope

- Genau ein Gleichheitszeichen.
- Genau die Variable `x`.
- Nicht-leere linke und rechte Seite.
- Exakte lineare Formen `a*x + b` pro Gleichungsseite.
- Kontrollierte Vor-Normalisierung linearer Seiten:
  - `2x` -> `2*x`
  - `2(x + 3)` -> `2*(x + 3)`
  - lineare Klammern werden zur kanonischen Seitenform ausgewertet.
- Unterstuetzte Beispiele:
  - `x + 3 = 7`
  - `2*x = 10`
  - `2x + 3 = 7`
  - `2(x + 3) = 10`
  - `2*x + 3 = 7`
  - `3*x - 5 = x + 7`
  - `1/2*x + 1/3 = 5/6`
  - `-x + 3 = 1`
  - `x - 1/2 = 3/2`
  - `0.5*x + 1 = 2`
  - `x + x = 4`
  - `x/2 + 1 = 3`
- Eindeutige Loesung, `no_solution` und `infinite_solutions`.

## Nicht-Scope

- Kein CAS.
- Keine quadratischen Gleichungen.
- Keine Gleichungssysteme.
- Keine Ungleichungen.
- Keine Wurzeln.
- Keine Potenzen.
- Keine Funktionen wie `sin`, `log`, `sqrt`.
- Keine mehreren Variablen.
- Keine Beweise.
- Keine allgemeine symbolische Algebra ausserhalb linearer Formen.

## Interne Normalform

Der Solver bringt beide Seiten intern in diese Form:

```text
a*x + b = c*x + d
```

Danach kann auf:

```text
(a - c) * x = d - b
```

normalisiert werden. Alle Koeffizienten werden als `fractions.Fraction` behandelt.

Vor dem Loesen legt der Solver im Ergebnis und Trace zusaetzlich ab:

- Top-level `prepared_text`, `simplified_text` und `canonical_text` fuer die gesamte Gleichung.
- `prepared_text`: Syntax-normalisierte Seitenform, z. B. `2*x+3`.
- `simplified_text`: Ergebnis des Algebra-Simplifier-Prepasses, z. B. `2 * x`.
- `canonical_text`: lineare Seitenform, z. B. `2*x + 6`.
- Trace-Schritt `algebra_simplifier_prepass` pro Seite.
- Trace-Schritt `normalize_equation_sides` mit linker/rechter Vorher-, Prepared-, Simplified- und Nachher-Form.

## Ergebnisstruktur

Recognition-Preview:

```json
{
  "status": "recognized",
  "mode": "linear_equation_mvp",
  "input": "2*x + 3 = 7",
  "normalized_input": "2*x + 3 = 7",
  "lhs": "2*x + 3",
  "rhs": "7",
  "variable": "x",
  "result": null,
  "verification": {"status": "recognized_not_solved"},
  "claim_scope": "linear_equation_recognition_mvp"
}
```

Solver-Ergebnis bei eindeutiger Loesung:

```json
{
  "status": "solved",
  "mode": "linear_equation_solver_mvp",
  "input": "2x + 3 = 7",
  "normalized_input": "2x + 3 = 7",
  "prepared_text": "2*x+3 = 7",
  "simplified_text": "2 * x + 3 = 7",
  "canonical_text": "2*x + 3 = 7",
  "variable": "x",
  "lhs": {
    "text": "2x + 3",
    "prepared_text": "2*x+3",
    "canonical_text": "2*x + 3"
  },
  "rhs": {
    "text": "7",
    "prepared_text": "7",
    "canonical_text": "7"
  },
  "normal_form": {
    "text": "2*x = 4"
  },
  "result": {
    "type": "linear_equation_solution",
    "variable": "x",
    "value": {
      "type": "rational",
      "numerator": 2,
      "denominator": 1,
      "text": "2"
    },
    "text": "x = 2"
  },
  "verification": {"status": "verified_by_substitution"},
  "claim_scope": "linear_equation_solver_mvp"
}
```

Bei `no_solution` und `infinite_solutions` wird kein einzelnes `x = ...` ausgegeben.

Fehlerergebnisse haben `result = null`, `verification.status = not_reached`, `claim_scope = no_claim_safe_shutdown`, `error.code`, `trace` und `trace_meta`.

## Proof Steps

Sicher verarbeitete lineare Gleichungen enthalten `proof_steps`. Diese Schritte sind maschinenlesbar und enthalten nur rekonstruierbare Operationen:

```json
[
  {
    "step": "prepare_input",
    "from": "2x + 3 = 7",
    "to": "2*x+3 = 7",
    "rule": "implicit_multiplication_normalization"
  },
  {
    "step": "simplify_input",
    "from": "2*x+3 = 7",
    "to": "2 * x + 3 = 7",
    "rule": "algebra_simplifier_prepass"
  },
  {
    "step": "extract_linear_forms",
    "lhs": "2x + 3",
    "rhs": "7",
    "lhs_form": "2*x + 3",
    "rhs_form": "0*x + 7"
  },
  {
    "step": "move_variable_terms",
    "result": "2*x = 4"
  },
  {
    "step": "divide_by_coefficient",
    "coefficient": "2",
    "result": "x = 2"
  },
  {
    "step": "verify_by_substitution",
    "lhs_value": "7",
    "rhs_value": "7",
    "status": "ok"
  }
]
```

Bei `no_solution` und `infinite_solutions` enthalten `proof_steps` keinen einzelnen `x = ...`-Schritt, sondern eine `classify_solution_set`-Klassifikation.

## Trace-Struktur

Recognition-Trace:

```json
[
  {"step": "validate_input", "status": "ok"},
  {"step": "split_equation", "status": "ok"},
  {"step": "detect_variable", "status": "ok"},
  {"step": "scope_check", "status": "ok"}
]
```

Solver-Trace enthaelt zusaetzlich Extraktion von linker/rechter Seite, Normalform, Loesungsschritt und Probe durch Einsetzen.

## Verification

Fuer `status = solved` ist eine exakte Probe verpflichtend:

```text
lhs_value = lhs_a * solution + lhs_b
rhs_value = rhs_a * solution + rhs_b
lhs_value == rhs_value
```

Nur dann wird `verification.status = verified_by_substitution` gesetzt und `claim_scope = linear_equation_solver_mvp` vergeben.

## Fehler Und Safe Shutdown

Unsupported Input wird nicht geraten, sondern sauber abgelehnt:

- `LINEAR_EQUATION_EMPTY_INPUT`
- `LINEAR_EQUATION_MISSING_EQUALS`
- `LINEAR_EQUATION_MULTIPLE_EQUALS`
- `LINEAR_EQUATION_EMPTY_SIDE`
- `LINEAR_EQUATION_MISSING_VARIABLE`
- `LINEAR_EQUATION_UNSUPPORTED_VARIABLE`
- `LINEAR_EQUATION_UNSUPPORTED_NONLINEAR_TERM`
- `LINEAR_EQUATION_UNSUPPORTED_FUNCTION`
- `LINEAR_EQUATION_UNSUPPORTED_POWER`
- `LINEAR_EQUATION_NOT_IMPLEMENTED`
- `LINEAR_EQUATION_SOLVER_VERIFICATION_FAILED`
- `LINEAR_EQUATION_UNSUPPORTED_DIVISION_BY_VARIABLE`
- `LINEAR_EQUATION_UNSUPPORTED_NONLINEAR_MULTIPLICATION`
- `LINEAR_EQUATION_DIVISION_BY_ZERO`
- `LINEAR_EQUATION_PARSE_ERROR`
- `LINEAR_EQUATION_UNSUPPORTED_TOKEN`

Fehlerausgaben enthalten `trace`, `trace_meta`, `error.code`, `verification.status = not_reached` und `claim_scope = no_claim_safe_shutdown`.

## Beispiele

Preview:

```bash
python3 -m bruce "x + 3 = 7" --linear-preview
```

Solver:

```bash
python3 -m bruce "2*x + 3 = 7" --linear-solve
```

Impliziter Koeffizient:

```bash
python3 -m bruce "2x + 3 = 7" --linear-solve
```

Kontrollierte lineare Klammer:

```bash
python3 -m bruce "2(x + 3) = 10" --linear-solve
```

JSON:

```bash
python3 -m bruce "2*x + 3 = 7" --linear-solve --output-format json
```

Textausgabe:

```text
BRUCE Linear Equation Solver
Status: solved
Input: 2*x + 3 = 7
Result: x = 2
Verification: verified_by_substitution
Claim scope: linear_equation_solver_mvp
```

No solution:

```text
x + 1 = x + 2
```

liefert `status = no_solution` und `verification.status = contradiction_verified`.

Infinite solutions:

```text
x + 1 = x + 1
```

liefert `status = infinite_solutions` und `verification.status = identity_verified`.

Unsupported:

```text
x^2 + 3 = 7
```

wird mit `LINEAR_EQUATION_UNSUPPORTED_POWER` oder einem gleichwertigen nichtlinearen Fehler abgelehnt.

Auch implizit nichtlineare Multiplikation wie:

```text
x(x + 1) = 2
```

wird abgelehnt, typischerweise mit `LINEAR_EQUATION_UNSUPPORTED_NONLINEAR_MULTIPLICATION`.

Weitere bewusst abgelehnte Beispiele:

```text
(x + 1)(x - 1) = 0
2x(x + 1) = 0
x^2 = 4
x**2 = 4
2^x = 8
1/(x + 1) = 2
x/(x + 1) = 2
sqrt(x) = 2
sin(x) = 0
```

## MCP

MCP meldet `linear_equation_solver` in `bruce_capabilities()` und stellt `bruce_solve_linear_equation` bereit. Das Preview-Tool `bruce_preview_linear_equation` bleibt erhalten.

## Spaetere Erweiterungen

- Weitere Simplifier-Regeln wie konstante Faltung und Distributiv-Regeln kontrolliert ergaenzen.
- Weitere lineare Klammer- und Distributivfaelle vorsichtig erweitern.
- Quadratic Equation Preview MVP vorbereiten: erkennen und klassifizieren, aber noch nicht loesen.
- Weiterhin keine quadratischen Gleichungen.
