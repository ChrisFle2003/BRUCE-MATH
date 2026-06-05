# Expression Tree MVP

## Ziel

Der Expression Tree MVP erweitert BRUCE um eine kleine, deterministische Struktur fuer einfache mathematische Ausdruecke.

Wichtig:
- kein Algebra-Solver
- kein CAS
- keine Gleichungsloesung
- keine externe Abhaengigkeit

## Datei

- `bruce/expression.py`

## Unterstuetzte Knotentypen

- `number`
- `symbol`
- `add`
- `sub`
- `mul`
- `div`
- `pow`

Interne Struktur:
- `ExpressionNode(node_type, value=None, name=None, left=None, right=None)`

## Serialisierung

Funktionen:
- `expression_to_dict(node)`
- `expression_from_dict(data)`

Fehlerhafte Eingaben werden mit `ExpressionError` abgelehnt.

## String-Ausgabe

Funktion:
- `expression_to_string(node)`

Beispiele:
- `number(2)` -> `"2"`
- `symbol("x")` -> `"x"`
- `add(number(2), symbol("x"))` -> `"2 + x"`
- `pow(symbol("x"), number(2))` -> `"x ^ 2"`

## Parser-Versionen

- `expression_parser_basic@v1`: Parser ohne Klammer-Support.
- `expression_parser_parentheses@v2`: Parser mit einfachem runden Klammer-Support.

Die alte Version bleibt dokumentiert und wird nicht still ueberschrieben.

## Parser (MVP)

Funktion:
- `parse_expression(text)`

Unterstuetzte Inputs (Beispiele):
- `2`
- `x`
- `2 + x`
- `2*x`
- `x ^ 2`
- `2*x + 0`
- `(x)`
- `(2 + x)`
- `2 * (x + 1)`
- `(2*x) + 0`
- `(x + 1) ^ 2`

Parser-Regeln:
- erlaubt: Zahlen, Symbole, `+ - * / ^`, Leerzeichen, runde Klammern
- nicht erlaubt: Funktionen wie `sin(x)`
- nicht erlaubt: Gleichungen
- nicht erlaubt: implizite Multiplikation wie `2(x+1)`
- nicht erlaubt: freie/unsichere Zeichen

Unausgewogene Klammern liefern einen strukturierten Parser-Fehler, aber keinen Crash.

## Analyse-API

Funktion:
- `analyze_expression(text)`

Rueckgabe:
- `status`: `parsed | invalid_input | unsupported_expression`
- `input`
- `component_versions`
- `expression` (dict oder `None`)
- `normalized_string` (string oder `None`)
- `trace` inkl. `component_version`-Schritt

Hinweis:
- Rewrite-Regeln sind als separater MVP-Layer in `bruce/rewrite_rules.py` implementiert.

## Bewusste Grenzen

- keine algebraische Vereinfachung
- kein Rewrite-System fuer allgemeine Mathematik
- keine Trigonometrie-/Log-Funktionen
- kein LLM
- keine Solver-Erweiterung

Dieser Layer ist nur die Grundlage fuer spaetere, explizit begrenzte Rewrite- und Algebra-Schritte.
