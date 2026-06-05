# ROADMAP

## Ziel

Die Roadmap definiert den kontrollierten Ausbau von BRUCE-CORE vom MVP zu einer stabilen `1.0.0`.

Umsetzungsebene:

- [EPICS](EPICS.md)
- [BACKLOG](BACKLOG.md)

## Prinzipien fuer alle Meilensteine

- No Trace -> No Claim.
- No Silent Overwrite.
- Version Everything.
- Trace Every Claim.
- Kein `eval`.
- Safe Shutdown bei Unsicherheit.

## Version 0.2.0 — Stabilisierung Core

### Scope

- Parser-Haertung fuer weitere Ausdrucksvarianten.
- Erweiterte Validierung fuer Module/Formeln/Templates.
- Verbesserte Trace-Qualitaet (konsistente Fehlerobjekte, klarere Verifikationsdaten).
- Ausbau CLI-UX (konsistente Lokalisierung aller Systemausgaben).

### Akzeptanzkriterien

- Alle bestehenden Tests gruen.
- Zusaetzliche Negativtests fuer Parser-Edge-Cases vorhanden.
- Modul-/Template-/Formel-Resolver validieren Pflichtfelder strikt.
- Trace-Index und Trace-Lookup bleiben reproduzierbar und stabil.

## Version 0.3.0 — Runtime-Haerte und Governance

### Scope

- Konfigurationsmodell (`config`-Datei) fuer Runtime-Optionen.
- Modul-Governance-Regeln (Aktivierung/Deprecation dokumentiert und technisch abgesichert).
- Strengere Versionierungs-Workflows (z. B. Checks gegen stille Ueberschreibungen).
- Erweiterte Sicherheits- und Fehlertelemetrie im Trace.

### Akzeptanzkriterien

- Konfiguration laesst sich ohne Codeaenderung fuer zentrale Runtime-Optionen setzen.
- Governance-Regeln sind dokumentiert und in Tests abgesichert.
- Jede Modul-/Formelaenderung ist versioniert und nachvollziehbar.
- Safe-Shutdown-Pfade sind fuer alle kritischen Fehlercodes getestet.

## Version 1.0.0 — Produktionsreifer Core

### Scope

- Stabile Core-Schnittstelle (CLI als Referenz, optionale API als Adapter).
- Vollstaendige Test- und Regression-Suite (inkl. Golden Outputs).
- Reproduzierbare Trace-Audits ueber Versionen hinweg.
- Betriebsdokumentation (Runbook, Incident-/Rollback-Strategie).

### Akzeptanzkriterien

- Definierte Release-Kriterien sind vollstaendig erfuellt.
- Golden-Output-Suite fuer Kernfaelle ist stabil.
- Trace-Replay liefert reproduzierbare Ergebnisse.
- Dokumentierte Betriebs- und Sicherheitsprozesse liegen vor.

## Nicht im Scope bis 1.0.0

- LLM-first-Core
- unkontrollierte Selbstverbesserungslogik
- nicht nachvollziehbare Antwortpfade ohne Trace

## Offene Punkte

- Finaler Entscheid fuer optionalen API-Adapter-Zeitpunkt.
- Finales Trace-Retention-Modell (Aufbewahrung/Archivierung).
- Finales Policy-Modell fuer Modulfreigaben im Teamprozess.
