# ERROR_MODEL

## Ziel

Fehler werden standardisiert codiert und im Trace dokumentiert.

## Fehlercodes

- `INVALID_INPUT`
- `LANGUAGE_UNKNOWN`
- `SUBJECT_UNKNOWN`
- `INTENT_UNKNOWN`
- `MODULE_NOT_FOUND`
- `TEMPLATE_NOT_FOUND`
- `FORMULA_VERSION_MISSING`
- `EXPRESSION_INVALID`
- `SLOT_MISSING`
- `TOOL_FAILED`
- `VERIFICATION_FAILED`
- `DIVISION_BY_ZERO`
- `SAFE_SHUTDOWN`
- `MCP_INVALID_REQUEST`
- `RUNTIME_PIPELINE_INVALID_INPUT`
- `RUNTIME_PIPELINE_INVALID_OPTIONS`
- `TASK_SPEC_INVALID`
- `LANGUAGE_ADAPTER_NO_MATCH`
- `GOAL_SEARCH_SOLVER_ERROR`
- Sequence-Pattern-Codes wie `SEQUENCE_PARSE_ERROR`, `SEQUENCE_TOO_SHORT`, `SEQUENCE_NO_PATTERN_FOUND`
- Known-Solution-Codes aus `bruce/known_solution.py`
- Rational-Power-Codes:
  - `POWER_UNSUPPORTED`
  - `POWER_EXPONENT_UNSUPPORTED`
  - `POWER_RESULT_TOO_LARGE`
- Rational-Root-Codes:
  - `ROOT_UNSUPPORTED`
  - `ROOT_NOT_EXACT`
  - `ROOT_DEGREE_UNSUPPORTED`
  - `ROOT_NEGATIVE_UNSUPPORTED`

## Mapping-Hinweise

- `LANGUAGE_UNKNOWN`, `SUBJECT_UNKNOWN`, `INTENT_UNKNOWN` fuehren typischerweise zu `safe_shutdown`.
- `MODULE_NOT_FOUND`, `TEMPLATE_NOT_FOUND`, `FORMULA_VERSION_MISSING` sind Struktur-/Konfigurationsfehler.
- `TOOL_FAILED` und `VERIFICATION_FAILED` sind Laufzeit-/Prueffehler.
- `DIVISION_BY_ZERO` fuehrt zu Safe Shutdown mit klarer Begruendung.
- `EXPRESSION_INVALID` fuehrt zu Safe Shutdown bei ungueltigem Rechenausdruck.
- Rational-Power/Root-Grenzfaelle werden deterministisch als `unsupported_expression` oder `invalid_input` klassifiziert und im kanonischen Trace als `safe_shutdown` dokumentiert.
- MCP-Validierungsfehler werden als `status: "invalid_request"` auf Antwort-Ebene beibehalten, enthalten aber im Trace `status: "safe_shutdown"` und `error.code: "MCP_INVALID_REQUEST"`.

## Trace-Integration

Jeder Fehlerfall soll mindestens enthalten:

- `error.code`
- `error.message` (kurz und sachlich)
- `status`
- `timestamp`
- `failed_at`
- `safe_shutdown_reason`
- bisherige Verarbeitungsschritte (soweit vorhanden)

Kompatibilitaet:

- `error_code` kann zeitlich befristet als Legacy-Feld mitgefuehrt werden.
- `error.code` ist das primaere Feld.
