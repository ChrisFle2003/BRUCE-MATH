# TECHNICAL_SPEC

## Ziel

Technische Grundlage fuer einen kleinen, testbaren BRUCE-CORE ohne Overengineering.

## Scope Phase 1

- Keine Web-API-Pflicht
- Kein LLM-Core
- Kein verteiltes System
- Keine Datenbank-Migrationen
- Fokus auf deterministische Verarbeitung und Tracebarkeit

## Kernpipeline

1. Input normalisieren
2. Sprache erkennen
3. Subject erkennen
4. Intent erkennen
5. Hierarchy-ID bestimmen
6. Modul laden (nur versioniert)
7. Template aufloesen (versioniert)
8. Slots fuellen
9. Tool ausfuehren (falls erforderlich)
10. Ergebnis verifizieren
11. Ausgabe erzeugen
12. Trace persistieren

## Kernkomponenten (logisch)

- `InputParser`
- `LanguageDetector`
- `SubjectRouter`
- `IntentClassifier`
- `HierarchyResolver`
- `ModuleLoader`
- `TemplateEngine`
- `ToolRegistry` (beginnend mit Calculator)
- `Verifier`
- `TraceLogger`
- `SafetyLayer`

## Datenartefakte

- Module (JSON, versioniert)
- Templates (JSON oder strukturierte Textvorlagen, versioniert)
- Formeln (versioniert)
- Traces (JSON, unveraenderlich)

## Sicherheitsregeln

- Kein `eval` fuer Formeln.
- Draft- oder Experimental-Module duerfen keine sicheren Antworten liefern.
- Bei Unklarheit: `safe_shutdown` statt Halluzination.

## Erfolgskriterien fuer Phase 1

- Dokumentierte Spezifikation vorhanden
- Modul- und Trace-Schema definiert
- Fehler- und Safety-Modell festgelegt
- Testszenarien inklusive Golden Output geplant
