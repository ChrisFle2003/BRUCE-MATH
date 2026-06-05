# BACKLOG

## Priorisierung

- `P0`: kritisch fuer naechsten stabilen Schritt
- `P1`: wichtig, aber nicht blockierend fuer den unmittelbaren Release
- `P2`: wertvoller Ausbau nach Stabilisierung

## Ticketformat

- `ID`
- `Epic`
- `Prioritaet`
- `Beschreibung`
- `Akzeptanzkriterien`
- `Abhaengigkeiten`

## P0 Tickets (naechster Fokus)

### T-0201 — Parser Edge Cases erweitern

- Epic: `E-020`
- Prioritaet: `P0`
- Beschreibung:
  Edge-Cases fuer Ausdrucksparser absichern (verschachtelte Klammern, lange Operator-Ketten, Dezimal/Unary-Kombinationen).
- Akzeptanzkriterien:
  - neue Testfaelle fuer Edge-Cases vorhanden
  - keine Nutzung von `eval`
  - alle Tests gruen
- Abhaengigkeiten:
  - keine

### T-0202 — Resolver Pflichtfeld-Checks haerten

- Epic: `E-020`
- Prioritaet: `P0`
- Beschreibung:
  Modul-/Formel-/Template-Resolver sollen fehlende Pflichtfelder explizit erkennen und sauber in Safe Shutdown mappen.
- Akzeptanzkriterien:
  - fehlende Pflichtfelder erzeugen deterministischen Fehlercode
  - Trace enthaelt klares Fehlerobjekt
  - Negativtests vorhanden
- Abhaengigkeiten:
  - T-0201

### T-0203 — Trace-Fehlerobjekt finalisieren

- Epic: `E-020`
- Prioritaet: `P0`
- Beschreibung:
  `error.code` als primäres Feld durchgaengig nutzen, Legacy `error_code` kontrolliert weiterfuehren.
- Akzeptanzkriterien:
  - alle Fehlerpfade setzen `error.code` und `error.message`
  - Migration in Doku klar terminiert
  - Kompatibilitaetstests vorhanden
- Abhaengigkeiten:
  - keine

### T-0204 — CLI-Lokalisierung abschliessen

- Epic: `E-020`
- Prioritaet: `P0`
- Beschreibung:
  Lokalisierung fuer Help, Fehlermeldungen und Versionausgabe konsistent halten und Regressionen verhindern.
- Akzeptanzkriterien:
  - `--help`, `--version`, Fehlermeldungen in `de`/`en` getestet
  - `--lang auto` Verhalten dokumentiert
- Abhaengigkeiten:
  - keine

## P1 Tickets (0.3.0-Vorbereitung)

### T-0301 — Runtime-Konfigurationsdatei einfuehren

- Epic: `E-030`
- Prioritaet: `P1`
- Beschreibung:
  Konfigurationsdatei fuer zentrale Runtime-Optionen (z. B. `decimal_style`, `lang`, Trace-Root, Policies).
- Akzeptanzkriterien:
  - Konfigurationsdatei wird eingelesen
  - CLI-Flags koennen Konfig ueberschreiben
  - Tests fuer Config-Fallbacks vorhanden
- Abhaengigkeiten:
  - T-0201

### T-0302 — Modul-Governance Workflow

- Epic: `E-030`
- Prioritaet: `P1`
- Beschreibung:
  Definiere und implementiere pruefbare Aktivierungsregeln fuer Module.
- Akzeptanzkriterien:
  - Statuswechselregeln dokumentiert
  - Verstoss gegen Regeln wird blockiert/markiert
  - Tests fuer Statuspfade vorhanden
- Abhaengigkeiten:
  - T-0301

### T-0303 — No-Silent-Overwrite Guards

- Epic: `E-030`
- Prioritaet: `P1`
- Beschreibung:
  Technische Checks gegen stille Ueberschreibungen bei Modulen/Formeln/Templates.
- Akzeptanzkriterien:
  - Guardrails in Tooling/Workflow aktiv
  - Dokumentierte Fehlermeldungen bei Verstoessen
- Abhaengigkeiten:
  - T-0301

## P2 Tickets (1.0.0-Vorbereitung)

### T-1001 — Golden Output Suite ausbauen

- Epic: `E-100`
- Prioritaet: `P2`
- Beschreibung:
  Regression-Suite mit stabilen Golden Outputs fuer Kern- und Negativfaelle.
- Akzeptanzkriterien:
  - Golden Output Artefakte versioniert
  - reproduzierbarer Testlauf in CI
- Abhaengigkeiten:
  - T-0201, T-0202

### T-1002 — Trace Replay Utility

- Epic: `E-100`
- Prioritaet: `P2`
- Beschreibung:
  Utility fuer Replay/Validierung bestehender Traces gegen aktuelle Engine.
- Akzeptanzkriterien:
  - Replay-CLI vorhanden
  - Abweichungen werden klar reportet
- Abhaengigkeiten:
  - T-1001

### T-1003 — Runbook und Incident-Prozess

- Epic: `E-100`
- Prioritaet: `P2`
- Beschreibung:
  Betriebsrunbook inkl. Fehlerdiagnose, Rollback und Eskalation.
- Akzeptanzkriterien:
  - Runbook dokumentiert und reviewt
  - Incident-Flows mit Checklisten vorhanden
- Abhaengigkeiten:
  - T-1001

## Definition of Done (global)

- Code + Tests + Doku sind konsistent.
- Keine unversionierten Artefakt-Ueberschreibungen.
- Tracebarkeit fuer relevante Pfade gegeben.
- Keine neuen Dependencies ohne klaren Mehrwert.
