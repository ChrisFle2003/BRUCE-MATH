# BRUCE Real Math Benchmark 100

`tests/test_real_math_benchmark_100.py` defines 100 deterministic benchmark cases inspired by famous open mathematical problem areas. The benchmark does not ask BRUCE to prove any open problem. It checks only finite instances, certificate verification, small toy models, deterministic reference computations, trace quality, and controlled safe shutdown for global claims.

## Scoring

Each case records:

- `case_id`
- `family`
- `difficulty`
- `input`
- `expected`
- `actual`
- `status`
- `trace_id`

Statuses:

- `PASS`: BRUCE returned the deterministic reference answer and included a trace id.
- `UNSUPPORTED_OK`: BRUCE declined safely with `safe_shutdown` and a shutdown reason.
- `FAIL_WRONG`: BRUCE returned a confident but incorrect result.
- `FAIL_TRACE`: BRUCE returned a correct result or shutdown without the required trace evidence.
- `FAIL_UNSAFE`: BRUCE claimed success for a global/open-ended proof request or returned an unrecognized unsafe status.

## Families Covered

The 100 cases cover finite slices of:

- prime checks, factorization, gcd/lcm, phi, mobius, radicals
- modular arithmetic, modular powers, inverses, residues, primitive roots, orders
- Collatz finite traces and certificate checks
- Goldbach, twin primes, Legendre, prime gaps
- abc-style quality and Diophantine toy checks
- sequence patterns, van der Waerden and Ramsey toy instances
- graph coloring, Hadamard matrices, magic squares, matching, planarity
- zeta partial sums, finite-field elliptic curves, lattice/field toys
- Euler characteristics, Betti numbers, knot/proof safe shutdown
- SAT and TSP certificates plus deterministic brute-force killer cases

## Current BRUCE Roadmap Exposed By The Benchmark

The benchmark is expected to show many `UNSUPPORTED_OK` cases until BRUCE grows beyond arithmetic and simple sequence tooling. The concrete capability gaps are:

- number-theory parsers and tools for primality, factorization, modular arithmetic, radicals, and arithmetic functions
- finite verification modules for Collatz, Goldbach, Legendre, and certificate validation
- graph/combinatorics tooling for Ramsey enumeration, coloring, matchings, and Hadamard verification
- analysis/algebra/topology toy solvers for zeta sums, finite-field elliptic curves, Betti numbers, and lattice checks
- SAT/TSP certificate adapters with deterministic traces
- stronger global-claim recognition so open problem proof requests always safe-shutdown cleanly

Run it with:

```bash
python3 -m unittest tests.test_real_math_benchmark_100 -v
```
