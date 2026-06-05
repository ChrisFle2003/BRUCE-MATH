# Rational Arithmetic

## Zweck

`bruce/rational_arithmetic.py` stellt einen deterministischen Modus fuer exakte Bruchrechnung bereit. Der Modus nutzt `fractions.Fraction`, arbeitet ohne `eval`, ohne CAS und liefert nur nachvollziehbare Claims mit kanonischem Trace.

## Unterstuetzter Scope

- Ganzzahlen, Brueche und Dezimalzahlen als exakte Fractions
- Wissenschaftliche Notation, soweit numerisch eindeutig
- Operatoren: `+`, `-`, `*`, `/`, `^`
- Klammern
- Unary `+` und Unary `-`
- Exakte Wurzeln:
  - `sqrt(rational)`
  - `root(rational, integer_degree)`

## Potenzen (eng begrenzt)

Potenzen werden nur exact und sicher geclaimt, wenn:

- Basis ist rational (`Fraction`)
- Exponent ist ganzzahlig
- Negative Exponenten nur bei Basis `!= 0`
- Ergebnis bleibt exakte `Fraction`
- Harte Limits greifen gegen zu grosse Exponenten/Resultate

Deterministische Fehlercodes:

- `POWER_UNSUPPORTED`
- `POWER_EXPONENT_UNSUPPORTED`
- `POWER_RESULT_TOO_LARGE`

## Wurzeln (eng begrenzt)

Wurzeln werden nur exact und sicher geclaimt, wenn:

- Degree ist ganzzahlig im dokumentierten Bereich
- Zaehler und Nenner perfekte `n`-te Potenzen sind
- Ergebnis exakt rational ist

Beispiele:

- `sqrt(4)` -> `2`
- `sqrt(4/9)` -> `2/3`
- `root(8,3)` -> `2`
- `sqrt(2)` -> kein Claim (`ROOT_NOT_EXACT`)
- `sqrt(-1)` -> kein Claim (`ROOT_NEGATIVE_UNSUPPORTED`)

Deterministische Fehlercodes:

- `ROOT_UNSUPPORTED`
- `ROOT_NOT_EXACT`
- `ROOT_DEGREE_UNSUPPORTED`
- `ROOT_NEGATIVE_UNSUPPORTED`

## Nicht-Scope

- Variablen und Symbole wie `x`
- Gleichungen mit `=`
- Trigonometrie/Log-Funktionen
- Approximationen als exakte Claims
- Symbolische Algebra / CAS

## Trace und Claim Scope

Erfolg:

- `status = solved`
- `claim_scope = exact_rational_arithmetic_mvp`
- `verification.status = exact_fraction_arithmetic`
- `proof_steps` enthalten konkrete Rechenschritte

Safe Shutdown:

- `trace_meta.status = safe_shutdown`
- `result = null`
- `verification.status = not_reached`
- `claim_scope = no_claim_safe_shutdown`
- `failed_at`, `safe_shutdown_reason`, `error.code`, `error.message` sind gesetzt

## CLI

Text:

```bash
python3 -m bruce "1/2 + 1/3" --exact
python3 -m bruce "2^-3" --exact
python3 -m bruce "root(8,3)" --exact
```

JSON:

```bash
python3 -m bruce "sqrt(4/9)" --exact --output-format json
python3 -m bruce "sqrt(2)" --exact --output-format json
```

## MCP

MCP meldet Rational Arithmetic in `bruce_capabilities()` und stellt `bruce_solve_rational_expression` bereit.

## Sicherheitsverhalten

Unsupported oder unsichere Eingaben fuehren zu Safe Shutdown statt Raten.

No Trace -> No Claim.
