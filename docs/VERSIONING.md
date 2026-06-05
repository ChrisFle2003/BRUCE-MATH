# VERSIONING

## Grundsatz

No Silent Overwrite.
Version Everything.
Trace Every Claim.

## Regeln

1. Formeln duerfen nicht ueberschrieben werden.
2. Templates duerfen nicht ueberschrieben werden.
3. Module duerfen nicht still ueberschrieben werden.
4. Jede Aenderung erzeugt eine neue Version.
5. Alte Versionen bleiben reproduzierbar.
6. Traces verweisen immer auf konkrete Versionen.
7. Falsche oder veraltete Formeln werden nicht geloescht, sondern als `rejected` oder `deprecated` markiert.

## Beispiel (Formelobjekt)

```json
{
  "formula_id": "MATH.ARITH.MULTIPLICATION.FORMULA.001",
  "version": "1.0.0",
  "expression": "a * b",
  "variables": {
    "a": "erster Faktor",
    "b": "zweiter Faktor"
  },
  "status": "active",
  "verification": "known_arithmetic_rule"
}
```

## Lebenszyklus-Status (empfohlen)

- `draft`
- `reviewed`
- `active`
- `deprecated`
- `rejected`
- `experimental`

## Governance-Hinweis

Statuswechsel und neue Versionen sollten mit Begruendung dokumentiert werden, damit spaetere Audits reproduzierbar bleiben.
