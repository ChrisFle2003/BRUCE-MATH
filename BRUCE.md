# BRUCE — Technisches Konzept und Entwicklungs-Briefing

## 1. Projektname / Arbeitstitel

**BRUCE-CORE**
Arbeitstitel: **Deterministic Knowledge Engine**

Alternative beschreibende Namen:

* **BRUCE Deterministic Knowledge System**
* **BRUCE Tool-Caller & Trace Engine**
* **BRUCE Modular Knowledge Compiler**
* **BRUCE Versioned Knowledge Engine**

Empfohlener Hauptname für das Repository:

```text
bruce-core
```

---

## 2. Executive Summary

BRUCE ist ein deterministisches, modular aufgebautes Wissens- und Tool-Caller-System. Es soll Eingaben nicht wie ein klassischer Chatbot frei beantworten, sondern sie strukturiert verarbeiten:

```text
Eingabe
→ Sprache erkennen
→ Syntax / Muster erkennen
→ Fachbereich erkennen
→ Intent bestimmen
→ Hierarchie-ID bestimmen
→ passendes Modul laden
→ Template auswählen
→ Slots mit geprüften Daten füllen
→ Tool verwenden, falls nötig
→ Ergebnis prüfen
→ Antwort erzeugen
→ Trace speichern
```

Der zentrale Unterschied zu einem normalen LLM-System:

```text
LLM darf helfen.
BRUCE entscheidet.
```

BRUCE soll also kein „magisches“ KI-System sein, sondern ein nachvollziehbarer, versionierter und auditierbarer Wissens-Baukasten. Fachwissen liegt nicht hart im Code, sondern in dynamischen Modulen, bevorzugt zunächst als JSON. Später können diese Module in Datenbanken wie PostgreSQL, SQLite oder Redis überführt werden, sofern dies notwendig wird.

Ein wichtiger Grundsatz lautet:

```text
No Trace → No Claim.
```

Das bedeutet: Jede Antwort, jede Berechnung, jede genutzte Formel, jedes Template und jeder Tool-Call muss nachvollziehbar dokumentiert werden.

Zusätzlich gilt:

```text
No Silent Overwrite.
Version Everything.
Trace Every Claim.
```

Formeln, Rechenwege, Templates und Wissensmodule dürfen nicht still überschrieben werden. Änderungen erzeugen neue Versionen. Alte Versionen bleiben reproduzierbar.

---

## 3. Ziel des Projekts

Ziel ist die Entwicklung eines stabilen BRUCE-CORE, der als Grundlage für unterschiedliche Fachmodule dient.

Der Core soll:

* Nutzereingaben analysieren
* Sprache erkennen
* Syntax und Muster erkennen
* Fachbereich bestimmen
* Intent erkennen
* Wissen hierarchisch einordnen
* passende JSON-Module laden
* Templates auswählen
* Daten und Variablen einsetzen
* bei exakten Aufgaben Tools verwenden
* Ergebnisse prüfen
* Antworten erzeugen
* alle Schritte als Trace dokumentieren
* Fehler sichtbar machen
* bei Unsicherheit sicher stoppen

BRUCE soll nicht sofort „alles können“. Das erste Ziel ist ein kleiner, sauberer, testbarer Kern.

Empfohlener Start:

```text
1. BRUCE-CORE spezifizieren
2. JSON-Modul-System definieren
3. Trace-Modell definieren
4. Formel-/Template-Versionierung definieren
5. Mathe als erstes Fachmodul umsetzen
6. Danach Deutsch, Physik, Chemie modular ergänzen
```

---

## 4. Problemstellung und Ausgangssituation

### 4.1 Ausgangsproblem

Klassische LLMs erzeugen flüssige Antworten, aber nicht automatisch prüfbare Antworten.

Typische Probleme:

* Antworten können halluziniert sein
* Quellen oder Rechenwege sind nicht zwingend nachvollziehbar
* Berechnungen können frei erfunden oder falsch sein
* interne Entscheidungswege sind nicht sichtbar
* spätere Reproduktion ist schwierig
* Änderungen an Wissen oder Formeln sind oft nicht versioniert
* Fehler verschwinden im Gespräch, statt als Lernsignal gespeichert zu werden

BRUCE soll diese Schwächen adressieren.

---

### 4.2 BRUCE-Antwort auf dieses Problem

BRUCE soll nicht primär „intelligenter“ wirken, sondern **strenger** arbeiten.

Normales LLM:

```text
Prompt rein
→ Wahrscheinlichkeitsraum
→ Antwort raus
```

BRUCE:

```text
Prompt rein
→ Analyse
→ Routing
→ Modul
→ Tool
→ Prüfung
→ Template
→ Trace
→ Antwort raus
```

BRUCE soll dadurch:

* reproduzierbar sein
* debugbar sein
* auditierbar sein
* versionierbar sein
* erweiterbar sein
* sicherer gegen Halluzinationen sein

---

## 5. Zielgruppe / Nutzerrollen

### 5.1 Primäre Nutzerrollen

| Rolle              | Beschreibung                                                   |
| ------------------ | -------------------------------------------------------------- |
| Endnutzer          | Stellt Fragen oder gibt Aufgaben ein                           |
| Entwickler         | Implementiert Core, Module, Tests und APIs                     |
| Wissensmodul-Autor | Erstellt JSON-Module, Formeln, Templates und Bedeutungsbäume   |
| Auditor / Prüfer   | Prüft Traces, Tool-Calls, verwendete Versionen und Fehlerfälle |
| Admin / Betreiber  | Konfiguriert System, Module, Policies und Datenquellen         |
| Codex-Agent        | Führt klar definierte Entwicklungsaufgaben im Repository aus   |

---

### 5.2 Sekundäre Nutzerrollen

| Rolle                   | Beschreibung                                               |
| ----------------------- | ---------------------------------------------------------- |
| Lehrer / Lernbegleiter  | Nutzt BRUCE für strukturierte Erklärungen                  |
| Schüler / Lernender     | Nutzt BRUCE für Mathe, Deutsch, Physik, Chemie             |
| Security-Analyst        | Nutzt BRUCE später für Policy-, Firewall- oder Audit-Logik |
| Forscher / Konzeptbauer | Nutzt BRUCE für strukturierte Wissensentwicklung           |

---

## 6. Kernidee des Produkts

BRUCE ist ein einziger stabiler Core mit vielen dynamischen Fachmodulen.

Nicht:

```text
BRUCE-Mathe
BRUCE-Deutsch
BRUCE-Physik
BRUCE-Chemie
BRUCE-Security
BRUCE-Life
```

Sondern:

```text
BRUCE-CORE
├── Modul: Mathe
├── Modul: Deutsch
├── Modul: Physik
├── Modul: Chemie
├── Modul: Security
├── Modul: Life
├── Modul: Philosophie
└── Modul: Forschung
```

Der Core bleibt stabil.
Die Fachmodule sind austauschbar, versionierbar und dynamisch erweiterbar.

---

### 6.1 Zentrale Produktformel

```text
BRUCE = Core + Module + Templates + Tools + Trace + Versionierung + Safe Shutdown
```

---

### 6.2 Zentrale Regeln

```text
R1: BRUCE ist kein reiner Chatbot.
R2: BRUCE ist kein LLM-first-System.
R3: Fachwissen gehört in Module.
R4: Jede Antwort braucht einen Trace.
R5: Jede Formel braucht eine Version.
R6: Jedes Template braucht eine Version.
R7: Jede Änderung erzeugt eine neue Version.
R8: Alte Versionen bleiben reproduzierbar.
R9: Tools schlagen Sprachgefühl.
R10: Bei Unsicherheit stoppt BRUCE sicher.
```

---

## 7. Hauptfunktionen

### 7.1 Input-Verarbeitung

BRUCE soll Eingaben entgegennehmen und normalisieren.

Beispiele:

```text
Was ist 17 mal 38?
Erkläre mir Gravitation mit dem Apfel.
Was bedeutet Freiheit philosophisch?
Was ist H2O?
```

---

### 7.2 Sprach- und Syntaxerkennung

BRUCE erkennt:

* Sprache
* Schlüsselwörter
* Zahlen
* Operatoren
* Frageform
* Fachbegriffe
* bekannte Pattern

Beispiel:

```text
"Was ist 17 mal 38?"
```

Erkannt:

```json
{
  "language": "de",
  "pattern": "multiplication",
  "numbers": [17, 38],
  "operator": "multiply"
}
```

---

### 7.3 Fachbereichserkennung

BRUCE ordnet Eingaben einem Fachbereich zu.

Beispiele:

| Eingabe                  | Fachbereich         |
| ------------------------ | ------------------- |
| „17 mal 38“              | math                |
| „Was bedeutet Freiheit?“ | german / philosophy |
| „Warum fällt ein Apfel?“ | physics             |
| „Was ist H2O?“           | chemistry           |
| „Was ist Default-Deny?“  | security            |

---

### 7.4 Intent-Erkennung

BRUCE unterscheidet zwischen unterschiedlichen Zielen.

Mögliche Intents:

```text
calculate
explain_simple
explain_technical
classify
compare
summarize
lookup
define
debug
audit
generate_plan
```

---

### 7.5 Hierarchie-Routing

Jede erkannte Aufgabe erhält eine Hierarchie-ID.

Beispiele:

```text
school.math.arithmetic.multiplication
school.german.semantics.word_meaning
school.physics.classical_mechanics.gravity
school.chemistry.compounds.water
security.network.firewall.default_deny
```

Diese IDs sind zentral für Routing, Module, Templates, Tests und Trace.

---

### 7.6 Modul-Loader

BRUCE lädt passende Wissensmodule.

Beispiele:

```text
modules/math/multiplication.json
modules/physics/gravity.json
modules/chemistry/water.json
modules/german/semantics/freiheit.json
```

---

### 7.7 Template Engine

BRUCE nutzt Templates für reproduzierbare Antworten.

Beispiel:

```text
"{a} mal {b} ergibt {result}."
```

Mit Slots:

```json
{
  "a": 17,
  "b": 38,
  "result": 646
}
```

Antwort:

```text
17 mal 38 ergibt 646.
```

---

### 7.8 Tool Caller

BRUCE ruft Tools auf, wenn exakte Ergebnisse benötigt werden.

Mögliche Tools:

* Calculator
* Unit Converter
* Formula Solver
* JSON Lookup
* Database Lookup
* Source Checker

Für Phase 1 sollte nur ein einfacher Calculator vorgesehen werden.

---

### 7.9 Verifier

BRUCE prüft vor Ausgabe:

* Sind alle Slots gefüllt?
* Ist das Modul vorhanden?
* Ist das Template vorhanden?
* Wurde ein benötigtes Tool genutzt?
* Ist das Ergebnis gültig?
* Gibt es eine Formel-Version?
* Gibt es einen Trace?
* Ist die Antwort erlaubt?

---

### 7.10 Trace Logger

Jeder Prozess wird als Trace gespeichert.

Ein Trace dokumentiert:

* Eingabe
* erkannte Sprache
* Fachbereich
* Intent
* Hierarchie-ID
* Modul-ID
* Modul-Version
* Template-ID
* Template-Version
* Formel-ID
* Formel-Version
* Tool-Call
* Ergebnis
* Status
* Fehler, falls vorhanden

---

### 7.11 Safe Shutdown

Wenn BRUCE nicht sicher antworten kann, stoppt er.

Beispiele:

```text
module_not_found
template_not_found
formula_missing
tool_failed
verification_failed
confidence_too_low
unsafe_request
```

Dann gibt BRUCE keine freie Halluzination aus, sondern eine sichere Fehlermeldung.

---

## 8. User Stories

| Rolle              | User Story                                                                                                                 |
| ------------------ | -------------------------------------------------------------------------------------------------------------------------- |
| Endnutzer          | Als Endnutzer möchte ich eine einfache Rechenfrage stellen, damit BRUCE mir ein korrektes, geprüftes Ergebnis liefert.     |
| Endnutzer          | Als Endnutzer möchte ich eine einfache Erklärung zu einem Fachbegriff erhalten, damit ich ihn verständlich einordnen kann. |
| Lernender          | Als Lernender möchte ich Rechenwege Schritt für Schritt sehen, damit ich verstehe, warum das Ergebnis stimmt.              |
| Entwickler         | Als Entwickler möchte ich neue Fachmodule als JSON hinzufügen, damit BRUCE ohne Core-Änderung wachsen kann.                |
| Entwickler         | Als Entwickler möchte ich Tests für Module schreiben, damit Änderungen nicht bestehende Antworten kaputtmachen.            |
| Auditor            | Als Auditor möchte ich Traces einsehen, damit ich nachvollziehen kann, wie eine Antwort entstanden ist.                    |
| Wissensmodul-Autor | Als Modul-Autor möchte ich Formeln versionieren, damit alte Rechenwege reproduzierbar bleiben.                             |
| Admin              | Als Admin möchte ich unsichere Module deaktivieren können, damit nur geprüfte Inhalte aktiv sind.                          |
| Codex-Agent        | Als Codex-Agent möchte ich klare Tasks und Akzeptanzkriterien erhalten, damit ich gezielt implementieren kann.             |

---

## 9. Funktionale Anforderungen

### 9.1 Core Pipeline

BRUCE muss eine feste Pipeline bereitstellen:

```text
Input
→ Language Detection
→ Syntax Detection
→ Subject Detection
→ Intent Detection
→ Hierarchy Routing
→ Module Loading
→ Template Selection
→ Slot Filling
→ Tool Calling
→ Verification
→ Response Building
→ Trace Logging
```

---

### 9.2 Modul-System

BRUCE muss JSON-Module laden können.

Ein Modul muss mindestens enthalten:

```text
id
version
subject
topic
language
hierarchy_id
patterns
template
status
verification
```

Für Rechenmodule zusätzlich:

```text
operation
slots
tool_required
formula_id
formula_version
```

---

### 9.3 Versionierung

BRUCE muss versionieren:

* Formeln
* Templates
* Module
* Regeln
* eventuell Tool-Konfigurationen

Pflichtregel:

```text
Keine stille Überschreibung.
Jede Änderung erzeugt eine neue Version.
```

---

### 9.4 Trace Logging

BRUCE muss jeden erfolgreichen und fehlgeschlagenen Lauf speichern.

Trace-Status:

```text
success
failed
safe_shutdown
rejected
tool_failed
verification_failed
```

---

### 9.5 Fehlerbehandlung

BRUCE muss Fehler strukturiert ausgeben.

Beispiele:

```text
LANGUAGE_DETECTION_FAILED
SUBJECT_UNKNOWN
INTENT_UNKNOWN
MODULE_NOT_FOUND
TEMPLATE_NOT_FOUND
SLOT_MISSING
TOOL_FAILED
FORMULA_VERSION_MISSING
VERIFICATION_FAILED
SAFE_SHUTDOWN
```

---

### 9.6 Mathe-MVP

Phase-1-Mathe muss mindestens Multiplikation unterstützen.

Empfohlene Erweiterung:

* Addition
* Subtraktion
* Division
* Klammern
* Punkt-vor-Strich
* Brüche über `Fraction`
* AST-basierte Auswertung

Diese Erweiterung ist aus vorherigen Anforderungen ableitbar, aber für den ersten MVP optional.

---

## 10. Nicht-funktionale Anforderungen

### 10.1 Performance

Für den MVP:

* JSON-Module müssen schnell lokal ladbar sein
* Einzelne Anfragen sollen ohne spürbare Verzögerung verarbeitet werden
* Keine unnötige Datenbankpflicht im ersten Schritt
* Caching kann später ergänzt werden

Annahme:

```text
Redis kann später als Cache genutzt werden, ist aber für Phase 1 nicht erforderlich.
```

---

### 10.2 Sicherheit

BRUCE muss sicher gegen unkontrollierte Ausführung sein.

Anforderungen:

* Keine dynamische Codeausführung aus JSON
* Keine `eval`-Logik für Formeln
* Keine stillen Modulüberschreibungen
* Keine aktiven Draft-Module für sichere Antworten
* Safe Shutdown bei Unsicherheit
* Tool-Calls müssen validierte Inputs erhalten
* Traces dürfen nicht manipulativ überschrieben werden

---

### 10.3 Skalierbarkeit

MVP:

* Lokale JSON-Module reichen aus

Später:

* SQLite für lokale Persistenz
* PostgreSQL für strukturierte Wissensdaten
* PostgreSQL `ltree` für Hierarchien
* Redis für Cache

Diese Technologien wurden in früheren BRUCE-Konzepten erwähnt, sollen aber nicht unnötig früh eingeführt werden.

---

### 10.4 Wartbarkeit

Anforderungen:

* klare Ordnerstruktur
* kleine Core-Komponenten
* Fachwissen nicht hart im Code
* JSON-Schema für Module
* Tests für Parser, Router, Module und Trace
* dokumentierte ADRs
* klare Codex-Regeln

---

### 10.5 Barrierefreiheit

Für Phase 1 ist keine UI zwingend definiert.

Falls eine UI entsteht:

* klare Sprache
* gut lesbare Kontraste
* Fehlermeldungen verständlich
* Trace optional ein-/ausklappbar
* Tastaturbedienbarkeit
* keine rein farbbasierten Statussignale

---

### 10.6 Datenschutz

Für Phase 1:

* Traces können Eingaben enthalten
* daher müssen Traces als potenziell sensible Daten behandelt werden
* keine unnötige Speicherung persönlicher Daten
* lokale Speicherung bevorzugt
* spätere Lösch- und Exportfunktionen einplanen

Offener Punkt:

```text
Es ist noch nicht final entschieden, ob Traces dauerhaft, rotierend oder projektbezogen gespeichert werden sollen.
```

---

## 11. Technische Anforderungen

### 11.1 Programmiersprache

Aus bisherigen BRUCE-Entscheidungen:

```text
Python 3.12+
```

---

### 11.2 Frameworks

Bekannte frühere Entscheidungen:

* FastAPI als möglicher Transport-Adapter
* Alembic für spätere DB-Migrationen
* PostgreSQL mit `ltree` für Hierarchien
* PostgreSQL + pgvector wurde in früheren BRUCE-Kontexten erwähnt, aber für dieses Modulkonzept nicht als Kernanforderung benötigt
* JSON als Startformat für Module

Für den MVP:

```text
Keine Web-API erforderlich.
Kein FastAPI-Zwang in Phase 1.
Kein PostgreSQL-Zwang in Phase 1.
JSON zuerst.
CLI oder einfacher Python-Entry-Point reicht.
```

---

### 11.3 Entwicklungsprinzipien

```text
Einfach vor komplex.
JSON vor Datenbank.
Mathe vor Deutsch.
Trace vor UI.
Tests vor Erweiterung.
LLM zuletzt.
```

---

### 11.4 Verbotene oder zu vermeidende Ansätze

```text
Kein LLM-first-Core.
Keine unversionierten Wissensänderungen.
Keine stillen Überschreibungen.
Kein eval für Formeln.
Keine große Datenbankarchitektur im MVP.
Keine Web-UI vor stabiler Pipeline.
Keine Module im Code verstecken.
```

---

## 12. Analyse der bestehenden Codebasis

### 12.1 Status der Analyse

Ein konkreter Repository-Dateibaum oder aktuelle Projektdateien wurden in dieser Anfrage nicht bereitgestellt. Daher kann keine echte Prüfung der vorhandenen Codebasis erfolgen.

Dieser Abschnitt basiert ausschließlich auf bekannten früheren BRUCE-Strukturen, Anforderungen und vorgeschlagenen Dateien.

Status:

```text
Repository nicht direkt analysiert.
Codebasis-Analyse nicht abschließend.
Technische Entscheidungen nur aus bekannten Anforderungen abgeleitet.
```

---

### 12.2 Bekannte / zuvor vorgeschlagene Struktur

Früher genannte oder empfohlene Dokumente:

```text
README.md
docs/BRUCE_CORE.md
docs/ROADMAP.md
docs/MODULE_SCHEMA.md
docs/TRACE_MODEL.md
docs/SAFETY_MODEL.md
docs/ERROR_MODEL.md
docs/TEST_STRATEGY.md
docs/CODEX_STRICT_MODE.md
docs/CODEX_MASTER_PROMPT.md
docs/ADR/
```

Früher genannte oder empfohlene Codebereiche:

```text
bruce/core/input_parser.py
bruce/core/language_detector.py
bruce/core/intent_classifier.py
bruce/core/subject_router.py
bruce/core/hierarchy_router.py
bruce/core/module_loader.py
bruce/core/template_engine.py
bruce/core/tool_caller.py
bruce/core/verifier.py
bruce/core/trace_logger.py
bruce/core/safety.py
bruce/tools/calculator.py
```

Früher genannte oder empfohlene Modulstruktur:

```text
modules/math/
modules/german/
modules/physics/
modules/chemistry/
modules/security/
modules/life/
```

---

### 12.3 Verwendete Technologien

Belegt aus bisherigen Anforderungen:

| Technologie        | Status                                                      |
| ------------------ | ----------------------------------------------------------- |
| Python 3.12+       | akzeptiert / bevorzugt                                      |
| JSON               | Startformat für Module                                      |
| PostgreSQL         | später möglich                                              |
| PostgreSQL `ltree` | für Hierarchien früher akzeptiert                           |
| FastAPI            | späterer Transport-Adapter möglich                          |
| Alembic            | später für Migrationen möglich                              |
| Redis              | optionaler Cache / dynamischer Speicher                     |
| LLM / Ollama       | nur als kontrollierte Hilfsschicht, nicht als Wahrheitskern |

---

### 12.4 Erkannte Patterns

Erkannte Muster aus bisherigen Konzepten:

* deterministische Pipeline
* Core/Module-Trennung
* JSON-first-Wissensmodule
* Template-basierte Antworten
* Tool-Caller statt freier Berechnung
* Trace-Pflicht
* Safe Shutdown
* Versionierung statt Überschreibung
* LLM nur als UI-/Interpretationsschicht
* Tests und Golden Outputs
* Codex Strict Mode: kein Coding ohne Plan

---

### 12.5 Mögliche Schwachstellen

Da das Repository nicht geprüft wurde, sind folgende Risiken allgemein formuliert:

| Risiko                     | Beschreibung                                                                         |
| -------------------------- | ------------------------------------------------------------------------------------ |
| Unklare Projektstruktur    | Falls bisher viele BRUCE-Ideen vermischt sind, muss der Core sauber getrennt werden. |
| Zu früher Datenbankeinsatz | PostgreSQL/Redis/FastAPI könnten das MVP unnötig verkomplizieren.                    |
| LLM-first-Gefahr           | BRUCE darf nicht zu einem normalen Chatbot werden.                                   |
| Fehlende Versionierung     | Formeln/Templates dürfen nicht überschrieben werden.                                 |
| Fehlende Tests             | Ohne Tests verliert BRUCE seine Reproduzierbarkeit.                                  |
| Trace-Lücken               | Ohne vollständigen Trace ist Auditierbarkeit nicht gegeben.                          |
| Zu viele Module am Anfang  | Mathe sollte zuerst stabil funktionieren, bevor Deutsch/Physik/Chemie folgen.        |

---

## 13. Vorgeschlagene Architektur

### 13.1 Gesamtarchitektur

```text
User Input
  ↓
BRUCE Core Pipeline
  ↓
Router
  ↓
Module Loader
  ↓
Template Engine
  ↓
Tool Caller
  ↓
Verifier
  ↓
Trace Logger
  ↓
Response
```

---

### 13.2 Frontend

Für Phase 1:

```text
Kein Frontend erforderlich.
CLI oder einfacher Python-Entry-Point genügt.
```

Später möglich:

* Web-UI
* API-UI
* Admin-UI für Module
* Trace Viewer
* Modul-Editor

Status:

```text
Frontend ist eine spätere Erweiterung.
Nicht MVP-kritisch.
```

---

### 13.3 Backend

Der Backend-Core besteht aus kleinen Komponenten:

| Komponente        | Aufgabe                             |
| ----------------- | ----------------------------------- |
| Input Parser      | Rohtext normalisieren               |
| Language Detector | Sprache erkennen                    |
| Syntax Detector   | Muster, Zahlen, Operatoren erkennen |
| Subject Router    | Fachbereich bestimmen               |
| Intent Classifier | Ziel bestimmen                      |
| Hierarchy Router  | Hierarchie-ID bestimmen             |
| Module Loader     | passendes JSON-Modul laden          |
| Template Engine   | Template mit Slots füllen           |
| Tool Caller       | Tools kontrolliert ausführen        |
| Verifier          | Ergebnis prüfen                     |
| Trace Logger      | Prozess dokumentieren               |
| Safety Layer      | Safe Shutdown steuern               |

---

### 13.4 Datenmodell

Für Phase 1:

```text
JSON-Dateien + Trace-Dateien
```

Später:

```text
SQLite oder PostgreSQL
```

Bekannte spätere Option:

```text
PostgreSQL ltree für Hierarchien
```

---

### 13.5 APIs

Für Phase 1:

```text
Keine HTTP-API nötig.
```

Später möglich mit FastAPI:

```text
POST /v1/query
GET /v1/traces/{trace_id}
GET /v1/modules
GET /v1/modules/{module_id}
POST /v1/modules
```

Status:

```text
API ist später sinnvoll, aber keine Phase-1-Pflicht.
```

---

### 13.6 Authentifizierung

Für Phase 1:

```text
Nicht relevant, solange lokal/CLI.
```

Später:

* API-Key
* lokale Admin-Rolle
* Modul-Schreibschutz
* getrennte Rollen für Nutzer, Auditor, Admin

Status:

```text
Authentifizierung ist offen und hängt von der späteren Deployment-Art ab.
```

---

### 13.7 Externe Integrationen

Belegt / erwähnt:

* Calculator Tool
* Unit Converter optional
* Formula Solver optional
* JSON Lookup
* spätere Datenbank
* LLM / Ollama optional als kontrollierte Hilfsschicht

Nicht für MVP:

* externe Cloud-KI
* große RAG-Infrastruktur
* komplexe Agenten-Orchestrierung

---

## 14. Datenmodell / Entitäten

### 14.1 Module

```json
{
  "id": "MATH.ARITH.MULTIPLICATION.001",
  "version": "1.0.0",
  "subject": "math",
  "topic": "multiplication",
  "language": "de",
  "hierarchy_id": "school.math.arithmetic.multiplication",
  "patterns": ["mal", "multipliziere", "*"],
  "slots": ["a", "b"],
  "operation": "multiply",
  "tool_required": "calculator",
  "template_id": "TPL.MATH.MULTIPLICATION.BASIC.001",
  "formula_id": "MATH.ARITH.MULTIPLICATION.FORMULA.001",
  "formula_version": "1.0.0",
  "status": "active",
  "verification": "exact"
}
```

---

### 14.2 Template

```json
{
  "template_id": "TPL.MATH.MULTIPLICATION.BASIC.001",
  "version": "1.0.0",
  "language": "de",
  "template": "{a} mal {b} ergibt {result}.",
  "required_slots": ["a", "b", "result"],
  "status": "active"
}
```

---

### 14.3 Formel

```json
{
  "formula_id": "MATH.ARITH.MULTIPLICATION.FORMULA.001",
  "version": "1.0.0",
  "expression": "a * b",
  "variables": {
    "a": "erster Faktor",
    "b": "zweiter Faktor"
  },
  "status": "active",
  "verification": "known_arithmetic_rule"
}
```

---

### 14.4 Trace

```json
{
  "trace_id": "TRACE-000001",
  "timestamp": "2026-05-31T00:00:00+02:00",
  "input": "Was ist 17 mal 38?",
  "language": {
    "detected": "de",
    "confidence": 0.99
  },
  "subject": {
    "detected": "math",
    "confidence": 1.0
  },
  "intent": {
    "detected": "calculate",
    "confidence": 1.0
  },
  "hierarchy_id": "school.math.arithmetic.multiplication",
  "module": {
    "id": "MATH.ARITH.MULTIPLICATION.001",
    "version": "1.0.0"
  },
  "template": {
    "id": "TPL.MATH.MULTIPLICATION.BASIC.001",
    "version": "1.0.0"
  },
  "formula": {
    "id": "MATH.ARITH.MULTIPLICATION.FORMULA.001",
    "version": "1.0.0"
  },
  "slots": {
    "a": 17,
    "b": 38
  },
  "tool_call": {
    "tool": "calculator",
    "operation": "multiply",
    "result": 646
  },
  "output": "17 mal 38 ergibt 646.",
  "status": "success"
}
```

---

### 14.5 Error

```json
{
  "trace_id": "TRACE-000002",
  "status": "safe_shutdown",
  "error_code": "MODULE_NOT_FOUND",
  "message": "Kein passendes Modul gefunden.",
  "input": "Erkläre mir flurpsige Gravitation",
  "suggested_next_action": "Neues Modul anlegen oder Begriff klären."
}
```

---

## 15. API-Konzept

Für Phase 1 ist keine API erforderlich. Trotzdem kann das spätere API-Konzept bereits dokumentiert werden.

### 15.1 Endpoint: Query

```text
POST /v1/query
```

Request:

```json
{
  "input": "Was ist 17 mal 38?",
  "language_hint": "de"
}
```

Response:

```json
{
  "trace_id": "TRACE-000001",
  "status": "success",
  "output": "17 mal 38 ergibt 646.",
  "subject": "math",
  "intent": "calculate"
}
```

---

### 15.2 Endpoint: Trace abrufen

```text
GET /v1/traces/{trace_id}
```

Response:

```json
{
  "trace_id": "TRACE-000001",
  "input": "Was ist 17 mal 38?",
  "status": "success",
  "module": {
    "id": "MATH.ARITH.MULTIPLICATION.001",
    "version": "1.0.0"
  }
}
```

---

### 15.3 Endpoint: Module listen

```text
GET /v1/modules
```

Response:

```json
{
  "modules": [
    {
      "id": "MATH.ARITH.MULTIPLICATION.001",
      "version": "1.0.0",
      "subject": "math",
      "status": "active"
    }
  ]
}
```

---

### 15.4 Validierung

Jeder Request muss validiert werden:

* Input darf nicht leer sein
* Sprache optional
* unbekannte Felder ignorieren oder ablehnen
* zu lange Eingaben begrenzen
* Tool-Inputs strikt prüfen

---

### 15.5 Fehlerfälle

| Fehlercode              | Bedeutung                  |
| ----------------------- | -------------------------- |
| INVALID_INPUT           | Eingabe ungültig           |
| LANGUAGE_UNKNOWN        | Sprache nicht erkannt      |
| SUBJECT_UNKNOWN         | Fachbereich nicht erkannt  |
| INTENT_UNKNOWN          | Intent nicht erkannt       |
| MODULE_NOT_FOUND        | Kein Modul gefunden        |
| TEMPLATE_NOT_FOUND      | Kein Template gefunden     |
| FORMULA_VERSION_MISSING | Formel-Version fehlt       |
| TOOL_FAILED             | Tool-Aufruf fehlgeschlagen |
| VERIFICATION_FAILED     | Prüfung fehlgeschlagen     |
| SAFE_SHUTDOWN           | Sicherer Stopp ausgelöst   |

---

## 16. UI-/UX-Konzept

### 16.1 Status

Für Phase 1 ist keine UI erforderlich.

Empfohlener Start:

```text
CLI / Terminal
```

---

### 16.2 Spätere Seiten

Falls eine Web-UI entsteht:

| Seite           | Zweck                                        |
| --------------- | -------------------------------------------- |
| Query Page      | Eingabe und Antwort                          |
| Trace Viewer    | vollständige Prozessansicht                  |
| Module Browser  | vorhandene Module anzeigen                   |
| Module Editor   | Module bearbeiten / versionieren             |
| Formula Browser | Formeln und Versionen anzeigen               |
| Error Dashboard | Fehlerfälle analysieren                      |
| Admin Settings  | aktive Module, Policies, Tools konfigurieren |

---

### 16.3 Komponenten

Mögliche Komponenten:

* Input Box
* Response Panel
* Trace Timeline
* Module Badge
* Version Badge
* Tool Call Viewer
* Error Card
* Safe Shutdown Notice
* JSON Inspector

---

### 16.4 Zustände

UI sollte folgende Zustände abbilden:

```text
idle
processing
success
safe_shutdown
error
tool_failed
verification_failed
```

---

### 16.5 User Flow

MVP-Flow:

```text
User gibt Frage ein
→ BRUCE analysiert
→ BRUCE lädt Modul
→ BRUCE nutzt Tool
→ BRUCE baut Antwort
→ BRUCE speichert Trace
→ User sieht Antwort
```

Späterer Audit-Flow:

```text
User öffnet Trace
→ sieht Sprache, Fach, Intent
→ sieht Modul-Version
→ sieht Template-Version
→ sieht Formel-Version
→ sieht Tool-Ergebnis
→ sieht Fehler oder Erfolg
```

---

## 17. Implementierungsplan

### Phase 1: Grundlage / Setup

Ziel:

```text
Repository-Struktur, Dokumentation, erste Schemata.
```

Aufgaben:

* `README.md` anlegen / aktualisieren
* `docs/CONCEPT.md` anlegen
* `docs/TECHNICAL_SPEC.md` anlegen
* `docs/MODULE_SCHEMA.md` anlegen
* `docs/TRACE_MODEL.md` anlegen
* `docs/SAFETY_MODEL.md` anlegen
* Grundstruktur für `bruce/`, `modules/`, `tests/`, `examples/` anlegen
* erstes Mathe-Modul definieren
* ersten Beispiel-Trace definieren

---

### Phase 2: Kernfunktionen

Ziel:

```text
Eine Eingabe kann durch die gesamte Pipeline laufen.
```

Aufgaben:

* Input Parser
* Language Detector minimal
* Subject Router minimal
* Intent Classifier minimal
* Hierarchy Router
* Module Loader
* Template Engine
* Calculator Tool
* Verifier
* Trace Logger
* Safe Shutdown

---

### Phase 3: UI / Feinschliff

Ziel:

```text
Noch keine große UI, aber nutzbare Ausgabe.
```

Aufgaben:

* CLI-Ausgabe verbessern
* Fehler verständlich anzeigen
* Trace-Datei ausgeben
* optional: einfacher Trace Viewer als späteres Ziel dokumentieren

---

### Phase 4: Tests

Ziel:

```text
BRUCE wird reproduzierbar.
```

Aufgaben:

* Unit Tests für Parser
* Unit Tests für Module Loader
* Unit Tests für Template Engine
* Unit Tests für Calculator
* Unit Tests für Trace Logger
* Tests für Safe Shutdown
* Golden Tests für erwartete Antworten und Traces

---

### Phase 5: Optimierung / Refactoring

Ziel:

```text
Core stabilisieren, bevor weitere Fächer dazukommen.
```

Aufgaben:

* Code vereinfachen
* JSON-Schema schärfen
* Fehlercodes vereinheitlichen
* Logging verbessern
* Versionierung härten
* Dokumentation aktualisieren
* erst danach weitere Module hinzufügen

---

## 18. Konkrete Entwicklungstasks

| Priorität | Task                                  | Beschreibung                                      | Dateien / Bereiche                                                | Akzeptanzkriterien                                             | Komplexität |
| --------- | ------------------------------------- | ------------------------------------------------- | ----------------------------------------------------------------- | -------------------------------------------------------------- | ----------- |
| P0        | Projektstruktur anlegen               | Grundordner und Docs erstellen                    | `README.md`, `docs/`, `bruce/`, `modules/`, `tests/`, `examples/` | Struktur existiert, keine unnötigen Dependencies               | niedrig     |
| P0        | Konzeptdatei erstellen                | Dieses Briefing als `docs/CONCEPT.md` speichern   | `docs/CONCEPT.md`                                                 | Datei enthält Ziel, Architektur, Anforderungen                 | niedrig     |
| P0        | Trace-Modell definieren               | JSON-Struktur für Traces dokumentieren            | `docs/TRACE_MODEL.md`                                             | Trace enthält Input, Module, Versionen, Tool, Status           | mittel      |
| P0        | Modul-Schema definieren               | Pflichtfelder für Module dokumentieren            | `docs/MODULE_SCHEMA.md`                                           | Schema enthält ID, Version, Subject, Pattern, Template, Status | mittel      |
| P0        | Formel-Versionierung definieren       | No Silent Overwrite dokumentieren                 | `docs/VERSIONING.md`                                              | Formeln/Templates/Module sind versioniert                      | mittel      |
| P1        | Erstes Mathe-Modul erstellen          | Multiplikation als JSON                           | `modules/math/multiplication.json`                                | Modul ist valide und aktiv                                     | niedrig     |
| P1        | Template für Multiplikation erstellen | Basisantwort definieren                           | `modules/math/templates/` oder Modul selbst                       | Template füllt `{a}`, `{b}`, `{result}`                        | niedrig     |
| P1        | Calculator Tool minimal               | Multiplikation ausführen                          | `bruce/tools/calculator.py`                                       | 17*38 ergibt 646                                               | niedrig     |
| P1        | Input Parser minimal                  | Zahlen und Operator „mal“ erkennen                | `bruce/core/input_parser.py`                                      | „17 mal 38“ wird korrekt erkannt                               | mittel      |
| P1        | Module Loader                         | JSON-Modul anhand Hierarchie laden                | `bruce/core/module_loader.py`                                     | Multiplikationsmodul wird geladen                              | mittel      |
| P1        | Template Engine                       | Slots einsetzen                                   | `bruce/core/template_engine.py`                                   | Antwort wird korrekt gerendert                                 | niedrig     |
| P1        | Trace Logger                          | Erfolgs-Trace schreiben                           | `bruce/core/trace_logger.py`                                      | Trace-Datei wird erzeugt                                       | mittel      |
| P1        | Safe Shutdown                         | Fehler bei fehlendem Modul                        | `bruce/core/safety.py`                                            | unbekannte Eingabe halluziniert nicht                          | mittel      |
| P2        | Verifier                              | Prüfung vor Antwort                               | `bruce/core/verifier.py`                                          | Antwort nur bei vollständigem Trace                            | mittel      |
| P2        | Unit Tests                            | Core-Komponenten testen                           | `tests/`                                                          | Tests laufen reproduzierbar                                    | mittel      |
| P2        | Golden Test                           | Beispielinput erzeugt erwarteten Output und Trace | `tests/golden/`                                                   | Output bleibt stabil                                           | mittel      |
| P3        | Weitere Mathe-Operationen             | Addition, Subtraktion, Division                   | `modules/math/`                                                   | Module funktionieren einzeln                                   | mittel      |
| P3        | AST-Rechner prüfen                    | Rechenwege für Klammern/Punkt-vor-Strich          | `bruce/tools/calculator.py`                                       | Schrittweise Rechnung möglich                                  | hoch        |
| P4        | Deutsch-Bedeutungsbaum MVP            | erstes Wortmodul, z.B. Freiheit                   | `modules/german/semantics/`                                       | Wort hat ID, Gewichtung, Template                              | mittel      |
| P4        | Physik-MVP                            | Gravitation als Modul                             | `modules/physics/gravity.json`                                    | einfache Erklärung mit Formel-Version                          | mittel      |
| P4        | Chemie-MVP                            | Wasser als Modul                                  | `modules/chemistry/water.json`                                    | H2O strukturiert erklärbar                                     | mittel      |

---

## 19. Teststrategie

### 19.1 Unit Tests

Unit Tests für:

* Input Parser
* Language Detector
* Subject Router
* Intent Classifier
* Module Loader
* Template Engine
* Calculator Tool
* Verifier
* Trace Logger
* Safety Layer

Beispiel-Testfälle:

```text
"Was ist 2 mal 5?" → subject=math
"2 mal 5" → operation=multiply
Template mit Slots → korrekte Antwort
fehlendes Modul → safe_shutdown
fehlende Formel-Version → verification_failed
```

---

### 19.2 Integration Tests

Integration Tests prüfen vollständige Pipeline:

```text
Input → Output + Trace
```

Beispiel:

Input:

```text
Was ist 17 mal 38?
```

Erwartung:

```text
Output: 17 mal 38 ergibt 646.
Trace enthält:
- subject=math
- intent=calculate
- module_id
- module_version
- formula_id
- formula_version
- tool_result=646
- status=success
```

---

### 19.3 E2E Tests

Für Phase 1 nur relevant, wenn CLI vorhanden ist.

Beispiel:

```text
python main.py "Was ist 2 mal 5?"
```

Erwartung:

```text
2 mal 5 ergibt 10.
```

Zusätzlich:

```text
Trace-Datei wurde geschrieben.
```

---

### 19.4 Manuelle Testfälle

Checkliste:

* [ ] einfache Multiplikation funktioniert
* [ ] unbekannte Eingabe löst Safe Shutdown aus
* [ ] fehlendes Modul halluziniert nicht
* [ ] Trace wird geschrieben
* [ ] Trace enthält Modul-Version
* [ ] Trace enthält Template-Version
* [ ] Trace enthält Formel-Version
* [ ] Tool-Ergebnis wird genutzt
* [ ] alte Formel-Version bleibt erhalten
* [ ] Draft-Modul wird nicht als sichere Wahrheit verwendet

---

## 20. Akzeptanzkriterien für das Gesamtprojekt

Das MVP gilt als akzeptiert, wenn:

* [ ] Repository-Struktur klar ist
* [ ] `docs/CONCEPT.md` existiert
* [ ] `docs/MODULE_SCHEMA.md` existiert
* [ ] `docs/TRACE_MODEL.md` existiert
* [ ] `docs/SAFETY_MODEL.md` existiert
* [ ] mindestens ein Mathe-Modul existiert
* [ ] Multiplikation funktioniert
* [ ] Antwort wird aus Template erzeugt
* [ ] Calculator Tool wird verwendet
* [ ] Trace wird geschrieben
* [ ] Trace enthält Modul-, Template- und Formel-Version
* [ ] unbekannte Eingabe führt zu Safe Shutdown
* [ ] Tests decken Erfolgs- und Fehlerpfade ab
* [ ] keine unnötigen Dependencies eingeführt wurden
* [ ] kein LLM für Wahrheitsentscheidungen benötigt wird

---

## 21. Risiken und technische Herausforderungen

| Risiko                    | Beschreibung                        | Gegenmaßnahme                   |
| ------------------------- | ----------------------------------- | ------------------------------- |
| Scope Creep               | Zu viele Fächer zu früh             | Mathe zuerst                    |
| LLM-first-Abdriften       | BRUCE wird normaler Chatbot         | Core-Regeln dokumentieren       |
| Fehlende Versionierung    | Rechenwege werden überschrieben     | Immutable Versioning            |
| Trace wird zu groß        | Zu viele Details                    | Trace-Schema klar halten        |
| JSON wird unübersichtlich | Viele Module wachsen chaotisch      | Hierarchie und Schema erzwingen |
| Zu frühe DB               | Projekt wird unnötig komplex        | JSON-first                      |
| Unsichere Tools           | Tool-Inputs falsch validiert        | strikte Validierung             |
| Halluzinationen           | System antwortet trotz Unsicherheit | Safe Shutdown                   |
| Codex macht zu viel       | Agent baut Architektur um           | Codex Strict Mode               |
| Fehlende Tests            | Reproduzierbarkeit bricht           | Golden Tests                    |

---

## 22. Offene Fragen

Da kein aktueller Repository-Zustand mitgeliefert wurde, sind folgende Punkte offen:

1. Existiert bereits ein Repository?
2. Wie heißt das aktuelle Repository?
3. Welche Dateien existieren bereits?
4. Gibt es bereits Python-Code?
5. Gibt es bereits Tests?
6. Gibt es bereits eine `docs/`-Struktur?
7. Gibt es bereits ADRs?
8. Gibt es bereits ein Modul-Schema?
9. Gibt es bereits eine Trace-Struktur?
10. Gibt es bereits einen Calculator?
11. Soll Phase 1 CLI-only bleiben?
12. Soll FastAPI sofort vorbereitet oder später ergänzt werden?
13. Sollen Traces als JSON-Dateien oder direkt in SQLite gespeichert werden?
14. Wie lange sollen Traces gespeichert werden?
15. Gibt es private Daten in Traces, die maskiert werden müssen?
16. Welche Modul-Versionierungsstrategie soll final gelten: SemVer oder einfache numerische Version?
17. Sollen Draft-Module im Repository liegen dürfen?
18. Wer darf Module auf `active` setzen?
19. Soll Codex nur Dokumente erzeugen oder später auch Code?
20. Welche Fächer kommen nach Mathe wirklich als nächstes: Deutsch, Physik oder Chemie?

---

## 23. Empfohlene nächste Schritte

### Sofort

1. Repository-Zustand prüfen.
2. Vorhandene Struktur dokumentieren.
3. Falls nicht vorhanden, `docs/CONCEPT.md` anlegen.
4. `docs/MODULE_SCHEMA.md` anlegen.
5. `docs/TRACE_MODEL.md` anlegen.
6. `docs/SAFETY_MODEL.md` anlegen.
7. `docs/VERSIONING.md` anlegen.
8. Erstes Mathe-Modul definieren.
9. Beispiel-Trace definieren.
10. Erst danach Core-Code implementieren.

---

### Danach

1. Minimalen Input Parser bauen.
2. Minimalen Module Loader bauen.
3. Minimalen Calculator bauen.
4. Template Engine bauen.
5. Trace Logger bauen.
6. Safe Shutdown bauen.
7. Tests schreiben.
8. Golden Test für Multiplikation erstellen.

---

### Nicht sofort

* Kein großes Frontend
* Keine Datenbankpflicht
* Kein Redis
* Kein FastAPI-Zwang
* Kein LLM
* Keine Chemie/Physik/Deutsch-Komplettsysteme
* Kein Agenten-System
* Kein automatisches Self-Improvement

---

# Empfohlene Datei- und Arbeitsstruktur

Falls noch nicht vorhanden, sollten folgende Dateien angelegt werden:

```text
docs/
├── CONCEPT.md
├── TECHNICAL_SPEC.md
├── TASKS.md
├── API_SPEC.md
├── TEST_PLAN.md
├── MODULE_SCHEMA.md
├── TRACE_MODEL.md
├── SAFETY_MODEL.md
├── VERSIONING.md
├── ERROR_MODEL.md
└── CODEX_STRICT_MODE.md
```

Empfohlene Projektstruktur:

```text
bruce-core/
├── README.md
├── docs/
│   ├── CONCEPT.md
│   ├── TECHNICAL_SPEC.md
│   ├── TASKS.md
│   ├── API_SPEC.md
│   ├── TEST_PLAN.md
│   ├── MODULE_SCHEMA.md
│   ├── TRACE_MODEL.md
│   ├── SAFETY_MODEL.md
│   ├── VERSIONING.md
│   ├── ERROR_MODEL.md
│   └── CODEX_STRICT_MODE.md
├── bruce/
│   ├── __init__.py
│   ├── core/
│   │   ├── input_parser.py
│   │   ├── language_detector.py
│   │   ├── syntax_detector.py
│   │   ├── intent_classifier.py
│   │   ├── subject_router.py
│   │   ├── hierarchy_router.py
│   │   ├── module_loader.py
│   │   ├── template_engine.py
│   │   ├── tool_caller.py
│   │   ├── verifier.py
│   │   ├── trace_logger.py
│   │   └── safety.py
│   └── tools/
│       ├── calculator.py
│       └── unit_converter.py
├── modules/
│   ├── math/
│   │   ├── multiplication.json
│   │   ├── addition.json
│   │   ├── subtraction.json
│   │   └── division.json
│   ├── german/
│   │   └── semantics/
│   │       └── freiheit.json
│   ├── physics/
│   │   └── gravity.json
│   └── chemistry/
│       └── water.json
├── examples/
│   ├── input_multiplication.txt
│   ├── output_multiplication.txt
│   └── trace_multiplication.json
├── traces/
│   └── .gitkeep
├── tests/
│   ├── test_input_parser.py
│   ├── test_module_loader.py
│   ├── test_template_engine.py
│   ├── test_calculator.py
│   ├── test_trace_logger.py
│   ├── test_safety.py
│   └── golden/
│       ├── multiplication_input.txt
│       ├── multiplication_output.txt
│       └── multiplication_trace.json
└── main.py
```

---

# Klare Zusammenfassung

BRUCE soll als deterministischer Wissens-Baukasten entwickelt werden.

Die erste Umsetzung soll klein, prüfbar und wartbar sein:

```text
1. Dokumentation zuerst
2. JSON-Modul-System zuerst
3. Trace-Modell zuerst
4. Versionierung zuerst
5. Mathe-MVP zuerst
6. Tests sofort
7. Datenbank später
8. LLM zuletzt
```

Der zentrale MVP:

```text
User fragt: "Was ist 17 mal 38?"

BRUCE:
- erkennt Deutsch
- erkennt Mathe
- erkennt Multiplikation
- lädt Multiplikationsmodul
- nutzt Calculator
- füllt Template
- schreibt Trace
- antwortet: "17 mal 38 ergibt 646."
```

Wenn BRUCE das sauber kann, ist der Kern geboren.

Danach können Deutsch, Physik, Chemie, Security und weitere Module kontrolliert ergänzt werden.

Finaler Leitsatz:

```text
BRUCE wächst dynamisch,
aber nicht chaotisch.

Keine stille Überschreibung.
Keine Antwort ohne Trace.
Keine Formel ohne Version.
Kein Tool ohne Prüfung.
Keine Halluzination bei Unsicherheit.
```
