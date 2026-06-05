# ALGEBRA_SIMPLIFIER

## Ziel

Algebra Simplifier MVP v1 ist eine kleine, deterministische API-Schicht ueber dem
bestehenden hart begrenzten Rewrite-N-Pass-Motor.

BRUCE kann einfache algebraische Ausdruecke ueber ein hart begrenztes,
versioniertes Rewrite-Profil vereinfachen.

## API

- `simplify_expression(expression_text, max_passes=3)`

Die Funktion delegiert an `analyze_rewrite_n_passes(...)` und mappt das Ergebnis
auf ein Simplifier-Ergebnis mit `status`, `before`, `after`, `applied_rules`,
`component_versions` und `trace`.

## CLI

Der Simplifier kann explizit ueber die CLI genutzt werden:

```bash
python3 -m bruce --simplify "((x + 0) * 1) + 0"
```

JSON-Ausgabe:

```bash
python3 -m bruce --simplify "x + 0" --output-format json
```

`--simplify` ist ein eigener Modus und wird nicht mit `--goal-search`,
`--sequence` oder einem zusaetzlichen normalen Query-Argument kombiniert.

## Unterstuetzte Vereinfachungen

- `x + 0 -> x`
- `0 + x -> x`
- `x * 1 -> x`
- `1 * x -> x`
- `x * 0 -> 0`
- `0 * x -> 0`

Es werden keine neuen Rewrite Rules eingefuehrt.

## Versionierung

- `algebra_simplifier_mvp@v1`
- `rewrite_n_passes_mvp@v1`
- `rewrite_one_pass_mvp@v1`
- `rewrite_rules_mvp@v1`
- einzelne Regelversionen `@v1`
- `expression_tree_mvp@v1`
- `expression_parser_parentheses@v2`

## Beispiel

```python
from bruce.algebra_simplifier import simplify_expression

result = simplify_expression("((x + 0) * 1) + 0")
print(result["before"])  # ((x + 0) * 1) + 0
print(result["after"])   # x
print(result["status"])  # simplified
```

Der Trace enthaelt einen Simplifier-Profil-Schritt und die darunterliegenden
Rewrite-Schritte mit `rule_id`, `version` und `pass_index`.

## Grenzen

- keine Gleichungen
- kein CAS
- kein Distributivgesetz
- keine Polynomvereinfachung
- keine Termsortierung
- keine neuen Regeln
- nur hart begrenzte Passes
- ungueltige Inputs enden mit `invalid_input`
- ungueltige Limits enden mit `invalid_limit`
