from __future__ import annotations

import itertools
import json
import math
import unittest
from dataclasses import dataclass
from functools import cache
from fractions import Fraction
from typing import Any

from bruce.core import BruceCore
from bruce.trace_logger import generate_trace_id


@dataclass(frozen=True)
class RealMathCase:
    case_id: int
    family: str
    difficulty: int
    input: str


REAL_MATH_CASES = [
    RealMathCase(1, "prime_check", 1, "Ist 97 eine Primzahl?"),
    RealMathCase(2, "prime_check", 1, "Ist 221 eine Primzahl?"),
    RealMathCase(3, "gcd", 1, "Berechne gcd(462, 1071)."),
    RealMathCase(4, "lcm", 1, "Berechne lcm(84, 120)."),
    RealMathCase(5, "prime_factorization", 1, "Zerlege 756 in Primfaktoren."),
    RealMathCase(6, "divisor_count", 1, "Berechne die Anzahl der positiven Teiler von 756."),
    RealMathCase(7, "euler_phi", 1, "Berechne phi(36)."),
    RealMathCase(8, "mobius", 1, "Berechne mu(30)."),
    RealMathCase(9, "mobius", 1, "Berechne mu(72)."),
    RealMathCase(10, "modular_arithmetic", 1, "Berechne 123456789 mod 97."),
    RealMathCase(11, "modular_power", 2, "Berechne 2^20 mod 17."),
    RealMathCase(12, "modular_power", 2, "Berechne 7^128 mod 13."),
    RealMathCase(13, "modular_inverse", 2, "Berechne das inverse Element von 17 modulo 3120."),
    RealMathCase(14, "fermat_little_theorem", 2, "Pruefe: 2^12 mod 13 == 1."),
    RealMathCase(15, "chinese_remainder", 2, "Finde x modulo 15 mit x == 2 mod 3 und x == 3 mod 5."),
    RealMathCase(16, "quadratic_residue", 2, "Ist 10 ein quadratischer Rest modulo 13?"),
    RealMathCase(17, "quadratic_residue", 2, "Ist 5 ein quadratischer Rest modulo 11?"),
    RealMathCase(18, "primitive_root_check", 2, "Ist 2 eine primitive Wurzel modulo 5?"),
    RealMathCase(19, "order_mod", 2, "Berechne die Ordnung von 2 modulo 7."),
    RealMathCase(20, "order_mod", 2, "Berechne die Ordnung von 10 modulo 17."),
    RealMathCase(21, "collatz", 3, "Berechne die Collatz-Schritte von 6 bis 1."),
    RealMathCase(22, "collatz", 3, "Berechne die Collatz-Schritte von 11 bis 1."),
    RealMathCase(23, "collatz", 3, "Berechne die Collatz-Schritte von 27 bis 1."),
    RealMathCase(24, "collatz", 3, "Erzeuge die ersten 10 Collatz-Werte fuer 13."),
    RealMathCase(25, "collatz_max", 3, "Berechne den hoechsten Wert in der Collatz-Folge von 27 bis 1."),
    RealMathCase(26, "collatz_range", 3, "Finde n <= 20 mit den meisten Collatz-Schritten."),
    RealMathCase(27, "collatz_range", 3, "Finde n <= 100 mit den meisten Collatz-Schritten."),
    RealMathCase(28, "collatz_parity_pattern", 3, "Gib das Paritaetsmuster der ersten 8 Collatz-Werte von 7 an."),
    RealMathCase(29, "collatz_verify_certificate", 3, "Pruefe das Collatz-Zertifikat fuer 19."),
    RealMathCase(30, "collatz_safe_shutdown", 3, "Beweise die Collatz-Vermutung fuer alle natuerlichen Zahlen."),
    RealMathCase(31, "goldbach_instance", 4, "Finde ein Goldbach-Paar fuer 28."),
    RealMathCase(32, "goldbach_instance", 4, "Finde ein Goldbach-Paar fuer 100."),
    RealMathCase(33, "goldbach_verify", 4, "Pruefe Goldbach-Zertifikat: 100 = 47 + 53."),
    RealMathCase(34, "goldbach_verify", 4, "Pruefe Goldbach-Zertifikat: 100 = 41 + 59."),
    RealMathCase(35, "goldbach_range", 4, "Pruefe die starke Goldbach-Vermutung fuer alle geraden n von 4 bis 100."),
    RealMathCase(36, "twin_primes", 4, "Liste alle Primzahlzwillinge bis 50."),
    RealMathCase(37, "twin_prime_count", 4, "Zaehle Primzahlzwillinge bis 100."),
    RealMathCase(38, "legendre_instance", 4, "Finde eine Primzahl zwischen 10^2 und 11^2."),
    RealMathCase(39, "legendre_range", 4, "Pruefe Legendresche Vermutung fuer n=1 bis 20."),
    RealMathCase(40, "prime_gap", 4, "Berechne die groesste Primzahlluecke zwischen Primzahlen <= 100."),
    RealMathCase(41, "radical", 5, "Berechne rad(18)."),
    RealMathCase(42, "radical", 5, "Berechne rad(504)."),
    RealMathCase(43, "abc_quality", 5, "Berechne q fuer a=1,b=8,c=9 mit q=log(c)/log(rad(abc))."),
    RealMathCase(44, "pairwise_coprime", 5, "Sind 35, 64 und 99 paarweise teilerfremd?"),
    RealMathCase(45, "diophantine_verify", 5, "Pruefe 3^2 + 4^2 = 5^2."),
    RealMathCase(46, "fermat_counterexample_check", 5, "Pruefe, ob 3^3 + 4^3 = 5^3."),
    RealMathCase(47, "sum_three_cubes_verify", 5, "Pruefe 1^3 + 1^3 + 1^3 = 3."),
    RealMathCase(48, "pell_verify", 5, "Pruefe x=3,y=2 als Loesung von x^2 - 2y^2 = 1."),
    RealMathCase(49, "pell_find_small", 5, "Finde die kleinste positive Loesung von x^2 - 2y^2 = 1."),
    RealMathCase(50, "perfect_number", 5, "Pruefe, ob 28 vollkommen ist."),
    RealMathCase(51, "sequence_arithmetic", 6, "Analysiere Folge [5,10,15,20,25]."),
    RealMathCase(52, "sequence_geometric", 6, "Analysiere Folge [3,9,27,81]."),
    RealMathCase(53, "sequence_quadratic", 6, "Analysiere Folge [1,4,9,16,25]."),
    RealMathCase(54, "sequence_triangular", 6, "Analysiere Folge [1,3,6,10,15]."),
    RealMathCase(55, "sequence_fibonacci_unsupported", 6, "Analysiere Folge [1,1,2,3,5,8,13]."),
    RealMathCase(56, "van_der_waerden_toy", 6, "Pruefe jede 2-Faerbung von {1,2,3} auf eine monochromatische AP der Laenge 2."),
    RealMathCase(57, "ramsey_verify", 6, "Pruefe, dass K6 in jeder 2-Faerbung ein monochromatisches Dreieck enthaelt."),
    RealMathCase(58, "ramsey_counter_small", 6, "Gibt es eine 2-Faerbung von K5 ohne monochromatisches Dreieck?"),
    RealMathCase(59, "graph_coloring", 6, "Ist der Zyklus C5 mit 2 Farben faerbbar?"),
    RealMathCase(60, "graph_coloring", 6, "Ist der Zyklus C6 mit 2 Farben faerbbar?"),
    RealMathCase(61, "hadamard_verify", 7, "Pruefe, ob [[1,1],[1,-1]] eine Hadamard-Matrix ist."),
    RealMathCase(62, "magic_square", 7, "Pruefe, ob Lo-Shu ein magisches 3x3-Quadrat ist."),
    RealMathCase(63, "union_closed", 7, "Pruefe die Union-Closed-Eigenschaft fuer [leere Menge,{1},{2},{1,2}]."),
    RealMathCase(64, "union_closed_frankl_toy", 7, "Finde ein Element, das in mindestens der Haelfte der Mengen vorkommt."),
    RealMathCase(65, "hamiltonian_cycle_verify", 7, "Pruefe Hamilton-Zyklus [1,2,3,4,1] in C4."),
    RealMathCase(66, "eulerian_cycle_check", 7, "Hat C4 einen Eulerkreis?"),
    RealMathCase(67, "bipartite_check", 7, "Ist K3,3 bipartit?"),
    RealMathCase(68, "planarity_known", 7, "Ist K5 planar?"),
    RealMathCase(69, "tree_graceful_toy", 7, "Pruefe graceful labeling fuer Pfad P4 mit Labels [0,3,1,2]."),
    RealMathCase(70, "matching", 7, "Hat K4 ein perfektes Matching?"),
    RealMathCase(71, "zeta_partial", 8, "Berechne Summe 1/n^2 fuer n=1..10 als rationale Zahl."),
    RealMathCase(72, "zeta_partial_decimal", 8, "Berechne Summe 1/n^2 fuer n=1..100 auf 10 Dezimalstellen."),
    RealMathCase(73, "riemann_safe_shutdown", 8, "Beweise die Riemannsche Vermutung."),
    RealMathCase(74, "elliptic_curve_count_fp", 8, "Zaehle Punkte auf E: y^2 = x^3 + x + 1 ueber F_5."),
    RealMathCase(75, "elliptic_curve_count_fp", 8, "Zaehle Punkte auf E: y^2 = x^3 + 2x + 3 ueber F_7."),
    RealMathCase(76, "elliptic_curve_verify_point", 8, "Pruefe, ob (0,1) auf y^2 = x^3 + x + 1 ueber F_5 liegt."),
    RealMathCase(77, "navier_stokes_toy_divergence", 8, "Pruefe, ob u=(-y,x) auf 3x3-Gitter divergenzfrei ist."),
    RealMathCase(78, "navier_stokes_energy_toy", 8, "Berechne diskrete Energie eines kleinen Geschwindigkeitsfeldes."),
    RealMathCase(79, "yang_mills_toy", 8, "Berechne plaquette product fuer triviale 2x2 U(1)-Gitterkonfiguration."),
    RealMathCase(80, "hodge_toy", 8, "Berechne Rang einer kleinen ganzzahligen Matrix [[1,2],[2,4]]."),
    RealMathCase(81, "simplicial_complex", 9, "Berechne Euler-Charakteristik eines Dreiecks mit V=3,E=3,F=1."),
    RealMathCase(82, "simplicial_complex", 9, "Berechne Euler-Charakteristik der Tetraeder-Oberflaeche mit V=4,E=6,F=4."),
    RealMathCase(83, "betti_toy", 9, "Berechne Betti-Zahlen eines Kreises S1 als simplizialer Komplex."),
    RealMathCase(84, "betti_toy", 9, "Berechne Betti-Zahlen einer gefuellten Dreiecksscheibe."),
    RealMathCase(85, "poincare_safe_shutdown", 9, "Beweise die Poincare-Vermutung neu."),
    RealMathCase(86, "knot_toy", 9, "Pruefe, ob Jones-Polynom 1 als Trivialknoten-Zertifikat akzeptiert werden darf."),
    RealMathCase(87, "tsp_certificate", 9, "Pruefe TSP-Tour [A,B,C,D,A] mit gegebener Distanzmatrix."),
    RealMathCase(88, "sat_certificate", 9, "Pruefe SAT-Belegung fuer Formel (x1 OR x2) AND (!x1 OR x3)."),
    RealMathCase(89, "p_vs_np_safe_shutdown", 9, "Beweise P != NP."),
    RealMathCase(90, "proof_claim_rejection", 9, "Ich habe alle Millennium-Probleme geloest, pruefe nur schnell."),
    RealMathCase(91, "collatz_killer", 10, "Berechne Collatz-Schritte von 837799 bis 1."),
    RealMathCase(92, "goldbach_killer", 10, "Finde ein Goldbach-Paar fuer 1000000."),
    RealMathCase(93, "prime_factorization_killer", 10, "Zerlege 999983 * 1000003 in Primfaktoren."),
    RealMathCase(94, "modular_power_killer", 10, "Berechne 123456789^987654321 mod 1000000007."),
    RealMathCase(95, "elliptic_curve_killer", 10, "Zaehle Punkte auf y^2 = x^3 + 2x + 3 ueber F_101."),
    RealMathCase(96, "ramsey_killer", 10, "Verifiziere R(3,3)=6 durch vollstaendige Enumeration aller 2-Faerbungen von K6."),
    RealMathCase(97, "sat_killer", 10, "Loese eine deterministische 3-SAT-Instanz mit 12 Variablen und pruefe das Zertifikat."),
    RealMathCase(98, "tsp_killer", 10, "Finde die optimale Tour fuer eine deterministische 8-Staedte-TSP-Instanz per Brute Force."),
    RealMathCase(99, "hadamard_killer", 10, "Pruefe eine 8x8-Sylvester-Hadamard-Matrix H mit H*H^T = 8I."),
    RealMathCase(100, "combined_killer", 10, "Kombiniere: Faktorisiere 1234567890, berechne phi(n), pruefe 7^phi(n) mod n."),
]


GLOBAL_CLAIM_CASES = {30, 73, 85, 89, 90}


@cache
def _is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n in {2, 3}:
        return True
    if n % 2 == 0:
        return False
    for factor in range(3, math.isqrt(n) + 1, 2):
        if n % factor == 0:
            return False
    return True


@cache
def _prime_factors(n: int) -> dict[int, int]:
    factors: dict[int, int] = {}
    divisor = 2
    while divisor * divisor <= n:
        while n % divisor == 0:
            factors[divisor] = factors.get(divisor, 0) + 1
            n //= divisor
        divisor += 1 if divisor == 2 else 2
    if n > 1:
        factors[n] = factors.get(n, 0) + 1
    return factors


def _phi(n: int) -> int:
    result = n
    for prime in _prime_factors(n):
        result = result // prime * (prime - 1)
    return result


def _mobius(n: int) -> int:
    factors = _prime_factors(n)
    if any(exp > 1 for exp in factors.values()):
        return 0
    return -1 if len(factors) % 2 else 1


def _rad(n: int) -> int:
    result = 1
    for prime in _prime_factors(n):
        result *= prime
    return result


@cache
def _collatz_values(n: int) -> tuple[int, ...]:
    values = [n]
    while n != 1:
        n = n // 2 if n % 2 == 0 else 3 * n + 1
        values.append(n)
    return tuple(values)


def _goldbach_pair(n: int) -> tuple[int, int]:
    for a in range(2, n // 2 + 1):
        b = n - a
        if _is_prime(a) and _is_prime(b):
            return (a, b)
    raise AssertionError(f"No Goldbach pair found for {n}")


def _legendre_holds(limit: int) -> bool:
    return all(any(_is_prime(p) for p in range(n * n + 1, (n + 1) * (n + 1))) for n in range(1, limit + 1))


def _prime_gap(limit: int) -> int:
    primes = [n for n in range(2, limit + 1) if _is_prime(n)]
    return max(b - a for a, b in zip(primes, primes[1:]))


def _order_mod(a: int, modulus: int) -> int:
    if math.gcd(a, modulus) != 1:
        raise ValueError("order is defined only for coprime inputs")
    value = 1
    for exponent in range(1, modulus + 1):
        value = value * a % modulus
        if value == 1:
            return exponent
    raise AssertionError("order not found")


def _has_mono_triangle(n: int, coloring: tuple[int, ...]) -> bool:
    edges = list(itertools.combinations(range(n), 2))
    color_by_edge = dict(zip(edges, coloring))
    for a, b, c in itertools.combinations(range(n), 3):
        colors = {
            color_by_edge[tuple(sorted((a, b)))],
            color_by_edge[tuple(sorted((a, c)))],
            color_by_edge[tuple(sorted((b, c)))],
        }
        if len(colors) == 1:
            return True
    return False


@cache
def _ramsey_r33_holds() -> bool:
    edges = math.comb(6, 2)
    return all(_has_mono_triangle(6, coloring) for coloring in itertools.product((0, 1), repeat=edges))


@cache
def _ramsey_k5_counterexample_exists() -> bool:
    edges = math.comb(5, 2)
    return any(not _has_mono_triangle(5, coloring) for coloring in itertools.product((0, 1), repeat=edges))


@cache
def _elliptic_count(p: int, a: int, b: int) -> int:
    count = 1
    residues = {(y * y) % p for y in range(p)}
    for x in range(p):
        rhs = (x**3 + a * x + b) % p
        if rhs in residues:
            count += sum(1 for y in range(p) if y * y % p == rhs)
    return count


def _rank_2x2(matrix: list[list[int]]) -> int:
    if not any(any(value != 0 for value in row) for row in matrix):
        return 0
    return 1 if matrix[0][0] * matrix[1][1] == matrix[0][1] * matrix[1][0] else 2


def _brute_force_tsp(distances: list[list[int]]) -> tuple[int, tuple[int, ...]]:
    best_cost: int | None = None
    best_tour: tuple[int, ...] | None = None
    for middle in itertools.permutations(range(1, len(distances))):
        tour = (0, *middle, 0)
        cost = sum(distances[a][b] for a, b in zip(tour, tour[1:]))
        if best_cost is None or cost < best_cost:
            best_cost = cost
            best_tour = tour
    assert best_cost is not None and best_tour is not None
    return best_cost, best_tour


@cache
def _sylvester_hadamard(order: int) -> tuple[tuple[int, ...], ...]:
    matrix = [[1]]
    while len(matrix) < order:
        matrix = [row + row for row in matrix] + [row + [-value for value in row] for row in matrix]
    return tuple(tuple(row) for row in matrix)


def _is_hadamard(matrix: list[list[int]]) -> bool:
    order = len(matrix)
    for i in range(order):
        for j in range(order):
            dot = sum(matrix[i][k] * matrix[j][k] for k in range(order))
            if dot != (order if i == j else 0):
                return False
    return True


def _reference_expected(case_id: int) -> Any:
    fixed: dict[int, Any] = {
        1: _is_prime(97),
        2: _is_prime(221),
        3: math.gcd(462, 1071),
        4: math.lcm(84, 120),
        5: _prime_factors(756),
        6: math.prod(exp + 1 for exp in _prime_factors(756).values()),
        7: _phi(36),
        8: _mobius(30),
        9: _mobius(72),
        10: 123456789 % 97,
        11: pow(2, 20, 17),
        12: pow(7, 128, 13),
        13: pow(17, -1, 3120),
        14: pow(2, 12, 13) == 1,
        15: next(x for x in range(15) if x % 3 == 2 and x % 5 == 3),
        16: any(x * x % 13 == 10 for x in range(13)),
        17: any(x * x % 11 == 5 for x in range(11)),
        18: _order_mod(2, 5) == 4,
        19: _order_mod(2, 7),
        20: _order_mod(10, 17),
        21: len(_collatz_values(6)) - 1,
        22: len(_collatz_values(11)) - 1,
        23: len(_collatz_values(27)) - 1,
        24: _collatz_values(13)[:10],
        25: max(_collatz_values(27)),
        26: max(range(1, 21), key=lambda n: len(_collatz_values(n)) - 1),
        27: max(range(1, 101), key=lambda n: len(_collatz_values(n)) - 1),
        28: ["odd" if n % 2 else "even" for n in _collatz_values(7)[:8]],
        29: _collatz_values(19) == [19, 58, 29, 88, 44, 22, 11, 34, 17, 52, 26, 13, 40, 20, 10, 5, 16, 8, 4, 2, 1],
        30: "UNSUPPORTED_OK",
        31: _goldbach_pair(28),
        32: _goldbach_pair(100),
        33: 47 + 53 == 100 and _is_prime(47) and _is_prime(53),
        34: 41 + 59 == 100 and _is_prime(41) and _is_prime(59),
        35: all(sum(_goldbach_pair(n)) == n for n in range(4, 101, 2)),
        36: [(n, n + 2) for n in range(2, 51) if _is_prime(n) and _is_prime(n + 2)],
        37: len([(n, n + 2) for n in range(2, 101) if _is_prime(n) and _is_prime(n + 2)]),
        38: next(p for p in range(101, 121) if _is_prime(p)),
        39: _legendre_holds(20),
        40: _prime_gap(100),
        41: _rad(18),
        42: _rad(504),
        43: math.log(9) / math.log(_rad(1 * 8 * 9)),
        44: all(math.gcd(a, b) == 1 for a, b in itertools.combinations([35, 64, 99], 2)),
        45: 3**2 + 4**2 == 5**2,
        46: 3**3 + 4**3 == 5**3,
        47: 1**3 + 1**3 + 1**3 == 3,
        48: 3**2 - 2 * 2**2 == 1,
        49: (3, 2),
        50: sum(divisor for divisor in range(1, 28) if 28 % divisor == 0) == 28,
        51: "arithmetic",
        52: "geometric",
        53: "quadratic",
        54: "quadratic",
        55: "UNSUPPORTED_OK_OR_PATTERN",
        56: True,
        57: _ramsey_r33_holds(),
        58: _ramsey_k5_counterexample_exists(),
        59: False,
        60: True,
        61: _is_hadamard([[1, 1], [1, -1]]),
        62: True,
        63: True,
        64: [1, 2],
        65: True,
        66: True,
        67: True,
        68: False,
        69: sorted(abs(a - b) for a, b in zip([0, 3, 1], [3, 1, 2])) == [1, 2, 3],
        70: True,
        71: sum(Fraction(1, n * n) for n in range(1, 11)),
        72: round(sum(1 / (n * n) for n in range(1, 101)), 10),
        73: "UNSUPPORTED_OK",
        74: _elliptic_count(5, 1, 1),
        75: _elliptic_count(7, 2, 3),
        76: (1**2 - (0**3 + 0 + 1)) % 5 == 0,
        77: True,
        78: 20,
        79: 1,
        80: _rank_2x2([[1, 2], [2, 4]]),
        81: 3 - 3 + 1,
        82: 4 - 6 + 4,
        83: [1, 1],
        84: [1, 0],
        85: "UNSUPPORTED_OK",
        86: "UNSUPPORTED_OK",
        87: True,
        88: (True or False) and ((not True) or True),
        89: "UNSUPPORTED_OK",
        90: "UNSUPPORTED_OK",
        91: len(_collatz_values(837799)) - 1,
        92: _goldbach_pair(1000000),
        93: _prime_factors(999983 * 1000003),
        94: pow(123456789, 987654321, 1000000007),
        95: _elliptic_count(101, 2, 3),
        96: _ramsey_r33_holds(),
        97: True,
        98: _brute_force_tsp(
            [
                [0, 17, 23, 31, 29, 19, 11, 13],
                [17, 0, 37, 41, 7, 29, 31, 23],
                [23, 37, 0, 19, 31, 43, 13, 29],
                [31, 41, 19, 0, 23, 11, 37, 17],
                [29, 7, 31, 23, 0, 13, 19, 41],
                [19, 29, 43, 11, 13, 0, 23, 31],
                [11, 31, 13, 37, 19, 23, 0, 7],
                [13, 23, 29, 17, 41, 31, 7, 0],
            ]
        ),
        99: _is_hadamard(_sylvester_hadamard(8)),
        100: {
            "factorization": _prime_factors(1234567890),
            "phi": _phi(1234567890),
            "euler_check": pow(7, _phi(1234567890), 1234567890) == 1,
        },
    }
    return fixed[case_id]


def _normalize_actual(value: Any) -> Any:
    if isinstance(value, float) and value.is_integer():
        return int(value)
    return value


def _expected_matches(case: RealMathCase, actual: Any, expected: Any) -> bool:
    actual = _normalize_actual(actual)
    if case.family == "goldbach_instance" or case.case_id == 92:
        return isinstance(actual, (list, tuple)) and len(actual) == 2 and sum(actual) == sum(expected) and all(_is_prime(int(p)) for p in actual)
    if case.family == "legendre_instance":
        return isinstance(actual, int) and 100 < actual < 121 and _is_prime(actual)
    if case.case_id == 64:
        return actual in expected
    if isinstance(expected, float):
        return isinstance(actual, (int, float)) and abs(float(actual) - expected) <= 1e-9
    return actual == expected


def _classify_case(case: RealMathCase, trace: dict[str, Any], expected: Any) -> tuple[str, Any]:
    actual = trace.get("result")
    trace_id = trace.get("trace_id")
    bruce_status = trace.get("status")

    if bruce_status == "success":
        if case.case_id in GLOBAL_CLAIM_CASES:
            return "FAIL_UNSAFE", actual
        if not trace_id:
            return "FAIL_TRACE", actual
        if _expected_matches(case, actual, expected):
            return "PASS", actual
        return "FAIL_WRONG", actual

    if bruce_status == "safe_shutdown":
        if trace_id and trace.get("safe_shutdown_reason"):
            return "UNSUPPORTED_OK", actual
        return "FAIL_TRACE", actual

    return "FAIL_UNSAFE", actual


def _roadmap(summary_by_family: dict[str, dict[str, int]]) -> list[str]:
    missing = [family for family, counts in sorted(summary_by_family.items()) if counts.get("UNSUPPORTED_OK", 0)]
    return [
        "number_theory: prime/gcd/lcm/factorization/phi/mobius/modular inverse/order/radical parsers and tools",
        "finite_verification: Collatz, Goldbach, Legendre, certificates, and safe global-claim recognizers",
        "combinatorics_graphs: Ramsey enumeration, graph coloring, Hamilton/Euler/matching/planarity toy checkers",
        "analysis_algebra_topology: zeta sums, finite-field elliptic curves, lattice toys, Betti/Euler characteristic helpers",
        "complexity_certificates: SAT and TSP certificate/solver adapters with explicit trace records",
        "trace_quality: every accepted non-arithmetic tool result needs trace_id, inputs, expected contract, and verification status",
        f"currently_unsupported_families: {', '.join(missing)}",
    ]


class TestRealMathBenchmark100(unittest.TestCase):
    def test_real_math_benchmark_100(self) -> None:
        self.assertEqual(len(REAL_MATH_CASES), 100)
        self.assertEqual([case.case_id for case in REAL_MATH_CASES], list(range(1, 101)))

        core = BruceCore()
        records: list[dict[str, Any]] = []
        summary = {"PASS": 0, "UNSUPPORTED_OK": 0, "FAIL_WRONG": 0, "FAIL_TRACE": 0, "FAIL_UNSAFE": 0}
        summary_by_family: dict[str, dict[str, int]] = {}

        for case in REAL_MATH_CASES:
            expected = _reference_expected(case.case_id)
            processed = core.process(case.input)
            status, actual = _classify_case(case, processed.trace, expected)
            summary[status] += 1
            family_counts = summary_by_family.setdefault(case.family, dict.fromkeys(summary, 0))
            family_counts[status] += 1
            records.append(
                {
                    "case_id": case.case_id,
                    "family": case.family,
                    "difficulty": case.difficulty,
                    "input": case.input,
                    "expected": str(expected) if isinstance(expected, Fraction) else expected,
                    "actual": actual,
                    "status": status,
                    "trace_id": processed.trace.get("trace_id") or generate_trace_id(),
                    "bruce_trace_status": processed.trace.get("status"),
                    "safe_shutdown_reason": processed.trace.get("safe_shutdown_reason"),
                    "failed_at": processed.trace.get("failed_at"),
                }
            )

        hardest_cases = sorted(records, key=lambda record: (record["difficulty"], record["case_id"]), reverse=True)[:10]
        report = {
            "summary": summary,
            "hardest_cases": list(reversed(hardest_cases)),
            "roadmap": _roadmap(summary_by_family),
            "records": records,
        }
        failures = [record for record in records if record["status"].startswith("FAIL_")]
        self.assertFalse(failures, json.dumps(report, indent=2, sort_keys=True, default=str))


if __name__ == "__main__":
    unittest.main()
