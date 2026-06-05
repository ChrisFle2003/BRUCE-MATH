# Changelog

Alle nennenswerten Aenderungen an BRUCE-CORE werden in dieser Datei dokumentiert.

## [0.1.0] - 2026-05-31

### Added

- Dokumentationsbasis fuer BRUCE-CORE unter `docs/`:
  - Repository-Analyse
  - Konzept, technische Spezifikation, API-Scope
  - Testplan, Modul-/Trace-/Safety-/Error-/Versioning-Modelle
  - Codex Strict Mode Leitlinien
- MVP-Implementierung als deterministische CLI-Pipeline:
  - Eingabeanalyse, Routing, Modulladen, Verifikation
  - Safe Shutdown statt spekulativer Antworten
  - Trace-Erzeugung pro Anfrage
- Trace-Persistenz:
  - append-only Trace-Dateien unter `traces/YYYY/MM/DD/`
  - append-only Index `traces/index.jsonl`
  - Trace-Lookup per `trace_id`
  - Trace-Listing mit Filtern (`status`, `date`, `module_id`, `limit`)
- Mathe-Module und versionierte Artefakte:
  - Multiplikation
  - Addition
  - Subtraktion
  - Division (inkl. Division-durch-0-Safe-Shutdown)
  - Ausdrucksmodul fuer Klammern/Operator-Prioritaet (ohne `eval`)
- Parser-Erweiterungen:
  - Mehrschritt-Ausdruecke via Shunting-Yard/RPN
  - Unary Minus
  - Dezimalzahlen (inkl. Komma-Eingabe)
- Lokalisierung:
  - Ausgabe-Templates fuer `de` und `en`
  - lokalisierte Safe-Shutdown-Ausgaben (`de`/`en`)
  - lokalisierte CLI-Systemmeldungen (`--lang auto|de|en`)
  - lokalisierte CLI-Hilfe (`--help` mit DE/EN-Headern)
- Dezimal-Ausgabeformat:
  - `--decimal-style dot|comma|auto`
  - `auto` orientiert sich an erkannter Sprache (`de` -> Komma, `en` -> Punkt)
- Versionsausgabe:
  - `--version` mit lokalisierter Capability-Uebersicht

### Security

- Kein `eval` fuer Formeln oder Ausdrucksauswertung.
- Deterministischer Safe-Shutdown-Pfad bei Unsicherheit/Fehlern.

### Testing

- Umfangreiche Unit-/Integration-/CLI-Testabdeckung fuer:
  - Routing und Modulauswahl
  - Safe-Shutdown-Szenarien
  - Trace-Persistenz und -Lookup
  - Mehrsprachigkeit und lokalisierte CLI/Help/Version-Ausgaben
