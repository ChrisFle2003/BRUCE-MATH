# REWRITE_RULES

## Ziel

Rewrite Rules MVP v1 bietet einen kleinen, deterministischen Rewrite-Layer
fuer Expression Trees in BRUCE.

BRUCE kann einfache Expression Trees mit einem hart begrenzten N-Pass-Verfahren
und versionierten Regeln umformen. Algebra Simplifier MVP v1 nutzt dieses Profil
als sichere API-Schicht, ohne neue Rewrite Rules einzufuehren.

## Unterstuetzte Regeln (v1)

- `additive_identity_right@v1`: `x + 0 -> x`
- `additive_identity_left@v1`: `0 + x -> x`
- `multiplicative_identity_right@v1`: `x * 1 -> x`
- `multiplicative_identity_left@v1`: `1 * x -> x`
- `multiplicative_zero_right@v1`: `x * 0 -> 0`
- `multiplicative_zero_left@v1`: `0 * x -> 0`

## Versionierung

- `rewrite_rules_mvp@v1`: Basisprofil der v1-Regeln
- `rewrite_one_pass_mvp@v1`: deterministisches One-Pass-Traversal-Profil
- `rewrite_n_passes_mvp@v1`: deterministisches, begrenztes N-Pass-Profil
- einzelne Regelversionen bleiben explizit (`...@v1`)

Keine stille Ueberschreibung: Regel-/Profilaenderungen erfordern neue Versionen.

## Funktionen und Unterschiede

- `apply_rewrite_rule_once(node, rule_id)`
Wendet genau eine benannte Regel auf den aktuellen Knoten an.

- `apply_first_matching_rule_once(node)`
Prueft die sechs v1-Regeln in fester Reihenfolge und wendet maximal eine an.

- `rewrite_one_pass(node)`
Laeuft genau einmal deterministisch durch den Baum und wendet pro besuchtem Knoten maximal eine Regel an.

- `rewrite_n_passes(node, max_passes=3)`
Fuehrt mehrere One-Pass-Durchlaeufe aus, hart begrenzt und mit Fruehstopp.

- `analyze_rewrite_once(expression_text)`
Parst den Ausdruck und rewritet nur den Root-Knoten (maximal eine Regel).

- `analyze_rewrite_one_pass(expression_text)`
Parst den Ausdruck und fuehrt genau einen One-Pass-Baumdurchlauf aus.

- `analyze_rewrite_n_passes(expression_text, max_passes=3)`
Parst den Ausdruck und fuehrt ein hart begrenztes N-Pass-Rewrite aus.

## Traversal-Reihenfolge (One-Pass)

One-Pass nutzt Post-Order Traversal:
1. linkes Kind
2. rechtes Kind
3. aktueller Knoten

So werden innere Ausdruecke zuerst behandelt.

## Deterministische Regelreihenfolge

`apply_first_matching_rule_once` prueft in dieser festen Reihenfolge:
1. additive_identity_right
2. additive_identity_left
3. multiplicative_identity_right
4. multiplicative_identity_left
5. multiplicative_zero_right
6. multiplicative_zero_left

## N-Pass-Limits

- `default max_passes = 3`
- `hard_max_passes = 10`
- `max_passes` muss ein `int` sein
- `bool` ist trotz Python-`int`-Vererbung explizit ungueltig
- negative Werte: `invalid_limit`
- nicht-ganzzahlige oder falsche Typen: `invalid_limit`
- `max_passes = 0`: keine Rewrite-Ausfuehrung

## Stop-Gruende

- `no_change`
- `max_passes_reached`
- `max_passes_zero`
- `invalid_limit`

## Trace

Bei angewendeten Regeln enthaelt der Trace mindestens:
- `step = apply_rewrite_rule_once`
- `status = matched`
- `rule_id`
- `version`
- `pass_index` (im N-Pass-Profil)
- `before`
- `after`

Damit ist jeder Rewrite-Schritt auditierbar.

## Beispiele

- `x + 0 -> x`
- `(x + 0) * 1 -> x`
- `((x + 0) * 1) + 0 -> x`

## Bewusste Grenzen

- kein unendlicher Fixpoint
- hartes Limit
- keine vollstaendige Vereinfachung
- kein CAS
- keine Gleichungsloesung
- kein Distributivgesetz
- keine neuen Regeln ausser den sechs v1-Regeln
