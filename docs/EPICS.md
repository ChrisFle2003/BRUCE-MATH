# EPICS

## Ziel

Dieses Dokument uebersetzt die Roadmap in handhabbare Epics mit klaren Ergebnissen.

## E-020 — Core Stabilisierung (Roadmap 0.2.0)

### Ergebnis

Ein robuster, deterministischer Core mit besserer Eingabehaerte und konsistenten Traces.

### Scope

- Parser-Edge-Cases absichern (Operator-/Klammer-/Unary-Kombinationen).
- Resolver-Validierung fuer Modul/Formel/Template Pflichtfelder.
- Einheitliche Fehlerdarstellung im Trace (`error.code`, `error.message`).
- CLI-Lokalisierung auf Vollstaendigkeit pruefen.

### Erfolgskriterien

- Keine stillen Fehlerpfade ohne Trace.
- Alle neuen Edge-Case-Tests gruen.
- Dokumentierte Resolver-Regeln und Fehlermapping konsistent.

## E-030 — Runtime & Governance (Roadmap 0.3.0)

### Ergebnis

Konfigurierbarer Betrieb mit nachvollziehbarer Modul-Governance und strikter Versionierung.

### Scope

- Runtime-Konfigurationsdatei fuer zentrale Optionen.
- Modul-Statusuebergaenge (`draft` -> `reviewed` -> `active`) mit Regeln.
- Guardrails gegen stille Ueberschreibungen von Artefakten.
- Erweiterte Trace-Telemetrie fuer Governance-Entscheidungen.

### Erfolgskriterien

- Zentrale Runtime-Optionen ohne Codeaenderung steuerbar.
- Governance-Regeln sind dokumentiert und testbar.
- Alle Artefaktaenderungen sind versioniert und reproduzierbar.

## E-100 — Production Readiness (Roadmap 1.0.0)

### Ergebnis

Ein releasefaehiger BRUCE-CORE mit stabilen Schnittstellen, Auditfaehigkeit und Betriebsdoku.

### Scope

- Stabile Core-Schnittstelle (CLI als Referenz).
- Vollstaendige Golden-Output-Regression-Suite.
- Trace-Replay/Replay-Checks fuer Reproduzierbarkeit.
- Betriebsrunbook inkl. Incident-/Rollback-Prozess.

### Erfolgskriterien

- 1.0.0-Gate definiert und erfuellt.
- Kernfaelle dauerhaft reproduzierbar.
- Betriebs- und Sicherheitsprozesse dokumentiert und pruefbar.
