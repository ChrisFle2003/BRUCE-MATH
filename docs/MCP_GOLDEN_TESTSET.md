# MCP Golden Testset

Dieses Golden-Testset sichert bewusst kleine deterministische Mathe- und
Sequenzfaelle fuer BRUCE-MCP ab. Es testet keine freie LLM-Erklaerung,
sondern stabile strukturierte Adapter- und MCP-Server-Ausgaben.

Die Faelle liegen in `tests/test_mcp_golden.py` und nutzen nur strukturierte
BRUCE-Adapterfunktionen aus `bruce/mcp_adapter.py`. Es gibt keine LLM-Logik,
keine Zufallslogik und keine Internetabfragen.

## Abgesicherte Faelle

- Sequenz `[5, 10, 15, 20]`
  - Muster: `arithmetische Folge`
  - Regel: `+5`
  - naechste Werte: `[25, 30, 35]`
- Sequenz `[20, 15, 10, 5]`
  - Muster: `arithmetische Folge`
  - Regel: `-5`
  - naechste Werte: `[0, -5, -10]`
- Sequenz `[10, 8, 6, 4]`
  - Muster: `arithmetische Folge`
  - Regel: `-2`
  - naechste Werte: `[2, 0, -2]`
- Sequenz `[4, 4, 4, 4]`
  - Regel-Format fuer Differenz `0`: `+0`
- Sequenz `[1, 4, 9, 16, 25]`
  - Muster: `Quadratzahlen`
  - Regel: `n^2`
  - naechste Werte: `[36, 49, 64]`
- Bereich `start=2`, `stop=20`, `step=2`
  - Ergebnis: `[2, 4, 6, 8, 10, 12, 14, 16, 18, 20]`
- Sequenz `[3, 9, 27, 81]`
  - Muster: `geometrische Folge`
  - Regel: `*3`
  - naechste Werte: `[243, 729, 2187]`
- Ausdruck `2 + 2 + 2 + 2 + 2`
  - optimierte Form: `5 * 2`
  - Ergebnis: `10`
- Ausdruck `2.5 + 2.5 + 2.5`
  - optimierte Form: `3 * 2.5`
  - Ergebnis: `7.5`
- Ausdruck `-2 + -2 + -2`
  - optimierte Form: `3 * -2`
  - Ergebnis: `-6`

## Hardening-Faelle

Die Regressionstests pruefen zusaetzlich, dass ungueltige Payloads sauber als
`invalid_request` zurueckgegeben werden:

- `bruce_analyze_sequence`: fehlende oder falsch typisierte `sequence`,
  boolesche oder zu grosse `next_values`, zu grosse `max_patterns`,
  unbekannte Felder.
- `bruce_generate_range`: `step=0`, unpassende Richtung fuer positive oder
  negative Schritte, boolesche Integer-Felder, unbekannte Felder.
- `bruce_optimize_expression`: gemischte Summanden, leere Expression,
  unbekannte Felder.

Die MCP-Server-Tests pruefen neben `tools/list` auch `tools/call` fuer:

- `bruce_analyze_sequence`
- `bruce_generate_range`
- `bruce_optimize_expression`

## Regression-Vertrag

Die Tests pruefen strukturierte Felder wie `pattern`, `rule`, `next_values`,
`values`, `optimized_form` und `result`. Frei formulierte Erklaerungstexte sind
nicht Teil dieses Golden-Vertrags.
