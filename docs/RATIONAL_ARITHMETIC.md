# Rational Arithmetic

## Zweck

`bruce/rational_arithmetic.py` stellt einen kleinen, deterministischen Modus fuer exakte Bruchrechnung bereit. Der Modus nutzt `fractions.Fraction`, verwendet den bestehenden Tokenizer und die bestehende RPN-Konvertierung aus `bruce/calculator.py`, und wertet nur den unterstuetzten Arithmetic-Scope aus.

## Unterstuetzter Scope

- Ganzzahlen, z. B. `1`, `-2`, `0`
- Brueche, z. B. `1/2`, `-3/4`, `10/5`
- Dezimalzahlen als exakte Dezimalbrueche, z. B. `0.1 + 0.2 -> 3/10`
- Operatoren: `+`, `-`, `*`, `/`
- Klammern
- Unary `+` und Unary `-`
- Wissenschaftliche Notation, soweit der bestehende Tokenizer sie akzeptiert, z. B. `1e-3`

## Nicht Unterstuetzter Scope

- Variablen und Symbole wie `x`
- Gleichungen mit `=`
- Funktionen wie `sin`, `cos`, `log`
- Wurzeln
- Potenzen wie `2^3`
- Symbolische Algebra
- Gleichungsloesung
- CAS-Funktionen

## CLI

Textausgabe:

```bash
python3 -m bruce "1/2 + 1/3" --exact
```

Alias:

```bash
python3 -m bruce "0.1 + 0.2" --rational
```

JSON-Ausgabe:

```bash
python3 -m bruce "1/2 + 1/3" --exact --output-format json
```

## Beispiel-JSON

```json
{
  "status": "solved",
  "mode": "rational_arithmetic",
  "input": "1/2 + 1/3",
  "normalized_input": "1/2 + 1/3",
  "result": {
    "type": "rational",
    "numerator": 5,
    "denominator": 6,
    "text": "5/6"
  },
  "trace": [
    {"step": "tokenize", "status": "ok", "token_count": 5},
    {"step": "to_rpn", "status": "ok", "token_count": 5},
    {"step": "evaluate_rational", "status": "ok"},
    {"step": "normalize_result", "status": "ok"}
  ],
  "verification": {
    "status": "exact_fraction_arithmetic"
  },
  "claim_scope": "exact_rational_arithmetic_mvp"
}
```

Die vollstaendige JSON-Ausgabe enthaelt zusaetzlich `trace_meta` und `canonical_trace` fuer append-only Trace-Persistenz.

## Trace Und Claim Scope

Bei Erfolg gilt:

```text
claim_scope = exact_rational_arithmetic_mvp
verification.status = exact_fraction_arithmetic
```

Der Claim beschraenkt sich auf exakte Bruchrechnung innerhalb des dokumentierten Operatorscopes. Er behauptet keine symbolische Vereinfachung, keine Gleichungsloesung und keine CAS-Faehigkeit.

## Sicherheitsverhalten

Unsupported oder ungueltige Eingaben fuehren zu Safe Shutdown:

- `status` ist `invalid_input` oder `unsupported_expression`
- `result` ist `null`
- `verification.status` ist `not_reached`
- `claim_scope` ist `no_claim_safe_shutdown`
- `error.code` und `trace_meta.error.code` dokumentieren den Grund

Beispiele:

- `1 / 0` -> `DIVISION_BY_ZERO`
- `x + 1/2` -> `UNSUPPORTED_EXPRESSION`
- leere Eingabe -> `EMPTY_EXPRESSION`

## MCP

MCP meldet Rational Arithmetic in `bruce_capabilities()` und stellt `bruce_solve_rational_expression` bereit. Das Tool delegiert direkt an `evaluate_rational_expression(...)` und erhaelt die strukturierte Resultatform inklusive `trace` und `trace_meta`.

## Bekannte Grenzen

- Keine Potenzen.
- Keine Wurzeln.
- Keine Funktionen.
- Keine Variablen.
- Keine Gleichungen.
- Keine symbolische Algebra.
- Der Modus wertet nur reine numerische rationale Ausdruecke aus.
