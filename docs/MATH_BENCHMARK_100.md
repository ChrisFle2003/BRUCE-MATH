# BRUCE Math Benchmark 100

Dieser Benchmark prueft BRUCE mit exakt 100 deterministischen Mathe-Queries im Format
`Was ist <expression>?`. Die Faelle steigen von einfachen Grundrechnungen bis zu
10 loesbaren BRUCE-Killer-Stressfaellen an.

Der Test liegt in `tests/test_math_benchmark_100.py` und nutzt BRUCE ausschliesslich
ueber `BruceCore.process(...)`. Die Referenzberechnung ist im Test isoliert und
verwendet Python `ast` mit Whitelist fuer Zahlen, Klammern, `+`, `-`, `*`, `/` und
unaere Vorzeichen. Es gibt keine Internet-, LLM-, CAS- oder unsicheren `eval`-Aufrufe.

Pro Fall prueft der Harness:

- `trace["status"] == "success"`
- `trace["result"]` gegen das Referenzergebnis
- vorhandene `trace_id`
- `trace["operation"]` ist `expression_eval` oder eine direkte Grundoperation

Bei Dezimal- und Float-Ergebnissen gilt eine Toleranz von `1e-9`.

Ausfalle werden als JSON im Assertion-Text dokumentiert, inklusive `case_id`, Input,
Expected/Actual, Trace-Status, `error_code`, `failed_at`, Operation, Trace-ID,
fehlgeschlagenen Checks und Laufzeit. Die Ausgabe enthaelt ausserdem Anzahl bestandener
und fehlgeschlagener Faelle, den langsamsten Fall, Durchschnittslaufzeit und ob alle
10 Killer-Faelle bestanden wurden.

Ausfuehrung:

```bash
python3 -m unittest tests.test_math_benchmark_100
```

Ergaenzender Core-Haertungsbenchmark fuer Rational/Power/Root/Linear/Safe-Shutdown:

```bash
python3 -m unittest tests.test_rational_linear_benchmark -v
```

Details siehe [RATIONAL_LINEAR_BENCHMARK](RATIONAL_LINEAR_BENCHMARK.md).
