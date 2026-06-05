# MODULE_SCHEMA

## Ziel

Module kapseln fachspezifische, versionierte Entscheidungs- und Ausfuehrungslogik.

## Mindeststruktur (Beispiel)

```json
{
  "id": "MATH.ARITH.MULTIPLICATION.001",
  "version": "1.0.0",
  "subject": "math",
  "topic": "multiplication",
  "language": "de",
  "hierarchy_id": "school.math.arithmetic.multiplication",
  "patterns": ["mal", "multipliziere", "*"],
  "slots": ["a", "b"],
  "operation": "multiply",
  "tool_required": "calculator",
  "template_id": "TPL.MATH.MULTIPLICATION.BASIC.001",
  "formula_id": "MATH.ARITH.MULTIPLICATION.FORMULA.001",
  "formula_version": "1.0.0",
  "status": "active",
  "verification": "exact"
}
```

## Feldregeln

- `id`: stabiler, eindeutiger Modulschluessel
- `version`: semantische Version des Moduls
- `subject`, `topic`, `hierarchy_id`: Routing-Basis
- `patterns`: sprachliche Trigger
- `slots`: benoetigte Variablen fuer Ausfuehrung
- `operation`: fachliche Tool-Operation, z. B. `multiply` oder `add`
- `tool_required`: benoetigtes Tool fuer exakte Berechnung
- `template_id`: referenziertes Antwort-Template
- `template_id_by_language` (optional): sprachspezifische Template-IDs, z. B. `de`/`en`
- `formula_id` + `formula_version`: referenzierte Formelversion
- `status`: Aktivierungszustand
- `priority` (optional): numerische Prioritaet fuer Resolver-Auswahl bei mehreren passenden Modulen (hoeher gewinnt)

## Zulaessige Statuswerte

- `draft`
- `reviewed`
- `active`
- `deprecated`
- `rejected`
- `experimental`

## Aktivierungsregeln

- Draft-Module duerfen keine sicheren Antworten erzeugen.
- Nur `active`-Module duerfen fuer verifizierte Antworten genutzt werden.
- Statuswechsel muessen versioniert und nachvollziehbar sein.
