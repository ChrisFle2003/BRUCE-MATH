# Release Notes

## BRUCE-CORE 0.1.1 (2026-06-01)

### Ziel dieser Version

`0.1.1` ist ein Hardening-Update des bestehenden MVP ohne Scope-Erweiterung.

### Aenderungen

- Eindeutige `trace_id` pro Lauf (Zeitstempel inkl. Mikrosekunden + UUID-Suffix)
- Erweiterte Trace-Qualitaet:
  - `normalized_input`
  - `raw_slots` vs. normalisierte `slots`
  - `result`
  - `verification.status`
  - `failed_at`
  - `safe_shutdown_reason`
  - Top-Level-IDs: `module_id`, `template_id`, `formula_id`
- Sprachdetektion minimal gehaertet (zus. Marker, weiterhin deterministisch)
- Doku mit realem MVP-Stand synchronisiert
- Repo-Bereinigung: keine generierten Python-Artefakte im Arbeitsstand

### Qualitaet

- Teststatus: `65` Tests, alle gruen.

## BRUCE-CORE 0.1.0 (2026-05-31)

### Ziel dieser Version

`0.1.0` liefert einen sauberen, deterministischen MVP-Startpunkt fuer BRUCE-CORE:

- strukturierte Eingabeverarbeitung
- versionierte Modulnutzung
- nachverfolgbare Traces
- sicherer Abbruch bei Unsicherheit

### Wichtigste Features

- Deterministische Mathe-Pipeline ohne `eval`
- Module: Multiplikation, Addition, Subtraktion, Division, Ausdrucksauswertung
- Safe Shutdown bei:
  - fehlendem Modul/Template/Formel
  - ungueltigem Ausdruck
  - Division durch 0
  - unklarer Klassifikation
- Trace-System mit:
  - append-only Dateiablage
  - append-only Index
  - Lookup per `trace_id`
  - filterbare Trace-Liste
- Mehrsprachige Ausgabe (`de`, `en`)
- CLI-UX:
  - lokalisierte Help-/Fehlermeldungen
  - `--version` mit Capability-Uebersicht
  - konfigurierbares Dezimalformat

### Beispiele

- Deutsch:
  - `python3 -m bruce "Was ist 17 mal 38?"`
- Englisch:
  - `python3 -m bruce "What is 17 times 38?"`
- Ausdruck:
  - `python3 -m bruce "Was ist (2 + 3) * 4?"`
- Trace-Lookup:
  - `python3 -m bruce --trace-id TRACE-<YYYYmmddHHMMSSffffff>-<6hex>`
- Version:
  - `python3 -m bruce --version --lang en`

### Qualität

- Teststatus zum Releasezeitpunkt: `47` Tests, alle gruen.

### Nicht enthalten (bewusst)

- keine Web-API
- keine Datenbankintegration
- kein LLM-Core
- keine Agenten-/Selbstverbesserungslogik
