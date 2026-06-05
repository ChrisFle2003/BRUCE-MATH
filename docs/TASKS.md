## P0 — Repository-Grundlage

### Task: Repository analysieren
Beschreibung:
Pruefe vorhandene Struktur, relevante Dateien und Technologien.

Betroffene Bereiche:
- README.md
- docs/
- tests/
- modules/
- bruce/

Akzeptanzkriterien:
- docs/REPOSITORY_ANALYSIS.md existiert
- vorhandene Struktur ist dokumentiert
- offene Punkte sind dokumentiert

Komplexitaet:
niedrig

### Task: Dokumentationsstruktur anlegen
Beschreibung:
Lege alle Basisdokumente fuer Konzept, Spezifikation, Safety, Fehler und Tests an.

Betroffene Bereiche:
- docs/

Akzeptanzkriterien:
- geforderte Dokumentdateien existieren
- Inhalte sind konsistent mit BRUCE-Prinzipien
- keine unnötigen Dependencies hinzugefuegt

Komplexitaet:
niedrig

### Task: Modul-Schema definieren
Beschreibung:
Definiere Struktur, Statuswerte und Mindestfelder fuer Module.

Betroffene Bereiche:
- docs/MODULE_SCHEMA.md
- modules/

Akzeptanzkriterien:
- Mindestfelder dokumentiert
- Statuswerte dokumentiert
- Regel "nur active fuer verifizierte Antworten" dokumentiert

Komplexitaet:
niedrig

### Task: Trace-Modell definieren
Beschreibung:
Definiere das minimale Trace-Format inklusive Version-Referenzen.

Betroffene Bereiche:
- docs/TRACE_MODEL.md
- examples/

Akzeptanzkriterien:
- Trace-Felder fuer Input, Routing, Modul, Tool und Output definiert
- Statuswerte dokumentiert
- Fehlerfaelle abbildbar

Komplexitaet:
niedrig

### Task: Versionierung definieren
Beschreibung:
Lege feste Regeln fuer Versionen von Formeln, Templates und Modulen fest.

Betroffene Bereiche:
- docs/VERSIONING.md

Akzeptanzkriterien:
- No Silent Overwrite dokumentiert
- Lebenszyklus und Statusmodell dokumentiert
- Reproduzierbarkeit alter Versionen gefordert

Komplexitaet:
niedrig

### Task: Safety Model definieren
Beschreibung:
Definiere Safe-Shutdown-Kriterien und deterministisches Verhalten bei Unsicherheit.

Betroffene Bereiche:
- docs/SAFETY_MODEL.md

Akzeptanzkriterien:
- Trigger fuer Safe Shutdown dokumentiert
- Beispielausgabe fuer sicheren Abbruch enthalten
- Halluzinationsverbot klar dokumentiert

Komplexitaet:
niedrig

## P1 — MVP-Planung

### Task: Erstes Mathe-Modul Multiplikation planen
Beschreibung:
Plane das erste aktive Modul fuer Multiplikation mit klarer Slot- und Tool-Definition.

Betroffene Bereiche:
- docs/MODULE_SCHEMA.md
- modules/math/

Akzeptanzkriterien:
- Modul-ID, Version, Slots, Formula/Template-Referenzen definiert
- Status `active` fuer verifizierte Nutzung vorgesehen

Komplexitaet:
niedrig

### Task: Calculator Tool planen
Beschreibung:
Definiere Schnittstelle und Verifikationsrolle eines deterministischen Calculator-Tools.

Betroffene Bereiche:
- docs/TECHNICAL_SPEC.md
- docs/TEST_PLAN.md

Akzeptanzkriterien:
- Tool-Input/Output logisch beschrieben
- Fehlerszenarien (`TOOL_FAILED`) beruecksichtigt

Komplexitaet:
mittel

### Task: Template Engine planen
Beschreibung:
Definiere versionierte Antwort-Templates mit Slot-Bindung.

Betroffene Bereiche:
- docs/TECHNICAL_SPEC.md
- docs/VERSIONING.md

Akzeptanzkriterien:
- Template-ID und Version zwingend
- keine stille Ueberschreibung erlaubt

Komplexitaet:
mittel

### Task: Trace Logger planen
Beschreibung:
Plane persistente Speicherung fuer nachvollziehbare, unveraenderliche Traces.

Betroffene Bereiche:
- docs/TRACE_MODEL.md
- docs/TECHNICAL_SPEC.md

Akzeptanzkriterien:
- Trace-ID-Strategie beschrieben
- Zeitstempel und Status verpflichtend

Komplexitaet:
mittel

### Task: Safe Shutdown planen
Beschreibung:
Definiere standardisierten Abbruchpfad fuer unsichere oder unvollstaendige Verarbeitung.

Betroffene Bereiche:
- docs/SAFETY_MODEL.md
- docs/ERROR_MODEL.md

Akzeptanzkriterien:
- Trigger + Fehlermapping dokumentiert
- nutzerverstaendliche Abbruchmeldung beschrieben

Komplexitaet:
mittel

## P2 — Qualitaet und Absicherung

### Task: Tests und Golden Outputs planen
Beschreibung:
Lege Unit-/Integrations-/manuelle Tests inklusive Golden Output fest.

Betroffene Bereiche:
- docs/TEST_PLAN.md

Akzeptanzkriterien:
- Multiplikations-Golden-Case definiert
- Negativfaelle fuer Safe Shutdown enthalten
- Verifikationsfehler abgedeckt

Komplexitaet:
mittel
