# SEQUENCE_PATTERN

## Zweck

Sequence Pattern V2 analysiert Zahlenfolgen deterministisch in festen Musterklassen.

BRUCE raet keine Zahlenfolgen.
BRUCE prueft unterstuetzte Musterklassen und dokumentiert den Claim-Scope.

No Pattern Trace -> No Pattern Claim.

## Musterklassen (V2)

- arithmetic
- geometric
- constant
- constant_second_difference
- linear (Formel)
- quadratic (Formel)
- divisibility_pattern (deskriptiv)
- modulo_pattern (deskriptiv)

## Versionierung

Die Analyse fuehrt explizite Komponenten-Versionen mit:
- `sequence_pattern_v2@v2`

Das Ergebnisobjekt enthaelt `component_versions`,
und der Trace enthaelt einen `component_version`-Schritt.

## Statuswerte

- `matched`
- `ambiguous`
- `no_match`
- `invalid_input`

## Ergebnisobjekt

`analyze_sequence(...)` liefert u. a.:

- `status`
- `pattern_type`
- `input_sequence`
- `next_values`
- `confidence`
- `formula`
- `component_versions`
- `trace` (Schrittliste)
- `matched_patterns`

## Next Values

`next_values` werden nur bei eindeutigem Match erzeugt.

Bei `invalid_input`, `no_match`, `ambiguous` gilt:

- `next_values = []`

## CLI Nutzung

Die CLI nutzt denselben deterministischen Analyzer wie die Python-API.

```bash
python3 -m bruce --sequence "5,10,15,20,25,30"
python3 -m bruce --sequence "5 10 15 20 25 30"
python3 -m bruce --sequence "5;10;15;20"
python3 -m bruce --sequence "5,10,15" --next-values 5
python3 -m bruce --sequence "5,10,15,20" --output-format json
```

Akzeptierte Trennzeichen: `,`, `;`, Leerzeichen.

Konflikte:

- `--sequence` nicht mit `--goal-search`
- `--sequence` nicht mit freiem Query-Argument

## Wichtiger Hinweis

BRUCE findet gepruefte Muster innerhalb unterstuetzter Musterklassen.
BRUCE behauptet nicht, dass dies die einzig moegliche Erklaerung ist.

## Nicht enthalten

- kein LLM
- keine OEIS-/Internet-Abfrage
- kein CAS
- kein allgemeiner Mathematikbeweiser
