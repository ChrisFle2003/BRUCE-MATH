# Quadratic Solver Contract

## Zweck

Dieses Dokument definiert den Vertrag fuer den Quadratic Solver in BRUCE. Der Preview-Modus bleibt Preview-only; der separate Solver-Modus loest nur quadratische Gleichungen mit exakt rationalen Nullstellen.

## Aktueller Status

- Preview Runtime-Status: `inactive_preview_only`.
- Solver Runtime-Status: `active_rational_roots_only`.
- Preview: `solution_claims_allowed` ist `false`, `result` bleibt `null`.
- Solver: `solution_claims_allowed` ist nur fuer exakt verifizierte rationale Nullstellen `true`.
- Preview Claim Scope bleibt `quadratic_equation_preview_no_solution_claim`.
- Solver Claim Scope ist `quadratic_equation_solver_mvp`.

## Solver-MVP-Scope

Unterstuetzt:

- Exakte Standardform `a*x^2 + b*x + c = 0` mit `a != 0`.
- Exakte Diskriminante `D = b^2 - 4*a*c`.
- Candidate-Root-Erzeugung nur, wenn `D` ein perfektes rationales Quadrat ist.
- Exakte Probe durch Einsetzen fuer jede behauptete reelle Nullstelle.
- Safe Shutdown, wenn eine Candidate Root nicht exakt verifiziert werden kann.

Bewusst nicht geloest:

- Irrationale Nullstellen, z. B. `x^2 - 2 = 0`.
- Komplexe Nullstellen, z. B. `x^2 + 1 = 0`.
- Faktorisierte Eingaben und allgemeine CAS-Umformungen.

## Erlaubte Result-Formen

Ein geloestes Ergebnis darf nur nach erfolgreicher Verifikation eines der folgenden Sets ausgeben.

```json
{
  "status": "solved",
  "result": {
    "type": "quadratic_equation_solution_set",
    "variable": "x",
    "solution_set": "two_real_roots",
    "values": [
      {"type": "rational", "text": "..."},
      {"type": "rational", "text": "..."}
    ]
  },
  "verification": {"status": "verified_by_substitution"},
  "claim_scope": "quadratic_equation_solver_mvp"
}
```

Fuer genau eine doppelte reelle Nullstelle:

```json
{
  "status": "solved",
  "result": {
    "type": "quadratic_equation_solution_set",
    "variable": "x",
    "solution_set": "one_repeated_real_root",
    "values": [
      {"type": "rational", "text": "..."}
    ]
  },
  "verification": {"status": "verified_by_substitution"},
  "claim_scope": "quadratic_equation_solver_mvp"
}
```

Irrationale oder komplexe Faelle werden im MVP nicht als Loesungsmenge behauptet:

```json
{
  "status": "unsupported_solution_type",
  "result": null,
  "verification": {"status": "not_reached"},
  "claim_scope": "no_claim_safe_shutdown"
}
```

## Verifikationspflicht

Fuer jede behauptete reelle Nullstelle `r` muss BRUCE exakt pruefen:

```text
a*r^2 + b*r + c == 0
```

Nur dann darf `verification.status = verified_by_substitution` gesetzt werden. Wenn die Probe fehlschlaegt, muss das Ergebnis ein Safe Shutdown mit `claim_scope = no_claim_safe_shutdown` sein.

## Unsupported Bis Auf Weiteres

Diese Faelle bleiben auch nach Contract-Einfuehrung Preview-only oder unsupported, bis sie separat spezifiziert sind:

- Irrationale Nullstellen, solange kein exaktes Wurzelobjekt existiert.
- Komplexe Nullstellen, solange kein komplexes Zahlenmodell existiert.
- Faktorisierte Eingaben wie `(x + 1)(x - 1) = 0`.
- Expansion von `(x + 1)^2 = 0`.
- Produkte variabler Terme wie `x*x = 4`.
- Allgemeine CAS-Umformungen.
- Mehrere Variablen.
- Funktionen wie `sqrt(x)`, `sin(x)` oder `log(x)`.

## Trace Contract

Ein aktiver Solver muss mindestens diese Trace-Schritte enthalten:

- `validate_input`
- `split_equation`
- `scope_check`
- `extract_lhs`
- `extract_rhs`
- `classify_polynomial_degree`
- `preview_discriminant`
- `classify_real_solution_set`
- `derive_candidate_roots`
- `verify_by_substitution`
- `emit_solution_claim`

Preview-Ausgaben duerfen die letzten vier Schritte nicht enthalten. Solver-Ausgaben duerfen `emit_solution_claim` nur mit `status = ok` enthalten, wenn `verify_by_substitution` erfolgreich war.

## Proof Steps

Solver-Ergebnisse enthalten zusaetzlich `proof_steps`. Diese Schritte sind maschinenlesbar und beschreiben die Herleitung der Kandidaten und die Verifikation:

- `extract_quadratic_forms`
- `classify_real_solution_set`
- `derive_candidate_roots`
- `verify_by_substitution`
- `emit_solution_claim`

Bei irrationalen oder komplexen Faellen endet `proof_steps` vor dem Claim-Schritt und dokumentiert den Abbruchgrund.

## Regression Contract

Solange der Solver nicht aktiv ist, muessen diese Invarianten gruen bleiben:

- Preview-JSON enthaelt `solver_contract.status = inactive_preview_only`.
- Preview-JSON enthaelt `solution_claims_allowed = false`.
- Preview-Text enthaelt `Result: not solved`.
- Preview-Text enthaelt kein `Result: x =`.
- Preview-Fehler verwenden `claim_scope = no_claim_safe_shutdown`.

Aktiver Solver:

- Solver-JSON enthaelt `solver_contract.status = active_rational_roots_only`.
- Solver-JSON enthaelt fuer geloeste Faelle `verification.status = verified_by_substitution`.
- Solver-JSON enthaelt fuer geloeste Faelle `proof_steps` mit `derive_candidate_roots`, `verify_by_substitution` und `emit_solution_claim`.
- Solver-Text enthaelt rationale Nullstellen nur bei `status = solved`.
- Irrationale und komplexe Faelle behalten `result = null`.
