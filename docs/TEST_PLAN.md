# TEST_PLAN

## Unit Tests

- Input Parser
- Language Detector
- Subject Router
- Intent Classifier
- Module Loader
- Template Engine
- Calculator
- Verifier
- Trace Logger
- Safety Layer

## Integration Test (MVP)

Input:
`Was ist 17 mal 38?`

Expected Output:
`17 mal 38 ergibt 646.`

Trace enthaelt mindestens:

- `subject=math`
- `intent=calculate`
- `module_id`
- `module_version`
- `template_id`
- `template_version`
- `formula_id`
- `formula_version`
- `tool_result=646`
- `status=success`

## Manuelle Testfaelle

- unbekannte Eingabe -> Safe Shutdown
- fehlendes Modul -> Safe Shutdown
- fehlende Formel-Version -> Verification Failed
- Draft-Modul -> nicht fuer sichere Antwort verwenden

## Erweiterter Integrationsfall (Addition)

Input:
`Was ist 17 plus 38?`

Expected Output:
`17 plus 38 ergibt 55.`

## Erweiterter Integrationsfall (Subtraktion)

Input:
`Was ist 17 minus 8?`

Expected Output:
`17 minus 8 ergibt 9.`

## Erweiterter Integrationsfall (Division)

Input:
`Was ist 21 geteilt durch 3?`

Expected Output:
`21 geteilt durch 3 ergibt 7.`

Negativfall:
`Was ist 17 geteilt durch 0?` -> Safe Shutdown (`DIVISION_BY_ZERO`)

## Erweiterter Integrationsfall (Ausdruck mit Klammern)

Input:
`Was ist (2 + 3) * 4?`

Expected Output:
`(2 + 3) * 4 ergibt 20.`

Negativfall:
`Was ist (2 + 3 * 4?` -> Safe Shutdown (`EXPRESSION_INVALID`)

Weitere Ausdrucksfaelle:
- `Was ist -3 + 5?` -> `-3 + 5 ergibt 2.`
- `Was ist 2,5 plus 1,25?` -> `2,5 plus 1,25 ergibt 3.75.`

## Teststrategie

- Erst Schema- und Contract-Tests.
- Dann E2E-Pfad fuer den Multiplikationsfall.
- Negativpfade gleichrangig mit Positivpfad absichern.
- Bei interner Modularisierung: nach jeder sinnvollen Extraktion Volltestlauf.

## Akzeptanz fuer Phase 1

- Golden Output reproduzierbar
- Trace-Felder konsistent mit `TRACE_MODEL.md`
- Kein Test nutzt `eval` fuer Berechnungen

## Aktueller Regression-Lauf

- Kommando: `python3 -m unittest discover -s tests -p 'test_*.py' -v`
- Ergebnis: `65` Tests, alle gruen.
