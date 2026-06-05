# Rational + Linear Benchmark

Dieser Benchmark ergaenzt `MATH_BENCHMARK_100` um gezielte Core-Haertungscases fuer:

- exakte rationale Arithmetik
- rationale Potenzen
- exakte rationale Wurzeln
- deterministische Safe-Shutdown-Cases
- linearen Gleichungssolver inkl. No-Solution/Infinite-Solutions

Testdatei:

- `tests/test_rational_linear_benchmark.py`

## Felder pro Case

Jeder Case protokolliert:

- `case_id`
- `input`
- `expected`
- `actual`
- `status`
- `trace_id`
- `runtime`
- `failure_reason`

Statuswerte:

- `PASS`
- `UNSUPPORTED_OK`
- `FAIL_WRONG`
- `FAIL_TRACE`

Regel:

- Ein falscher sicherer Claim (`FAIL_WRONG`) ist schwerer als ein sauberer Safe Shutdown (`UNSUPPORTED_OK`).

## Ausfuehrung

```bash
python3 -m unittest tests.test_rational_linear_benchmark -v
```
