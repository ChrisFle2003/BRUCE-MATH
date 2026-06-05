# CONCEPT

## BRUCE-Kernsatz

BRUCE ist ein deterministischer Wissens-Baukasten,
der Eingaben hierarchisch einsortiert,
fachspezifische Module lädt,
Templates mit geprüften Daten füllt,
Tools für exakte Ergebnisse nutzt,
Fehler sichtbar macht
und jede Ausgabe als Trace dokumentiert.

## Leitprinzipien

- No Trace -> No Claim.
- No Silent Overwrite.
- Version Everything.
- Trace Every Claim.

## Nicht-Ziele

- BRUCE ist kein normaler Chatbot.
- BRUCE ist kein reines LLM-System.
- BRUCE ist kein RAG ohne Kontrolle.
- BRUCE ist keine unkontrollierte Seed-AI.
- BRUCE darf nicht ohne Trace sichere Aussagen ausgeben.

## Zielbild Phase 1 (MVP)

Minimaler End-to-End-Fall:

- Input: `Was ist 17 mal 38?`
- Sprache: `de`
- Fachbereich: `math`
- Intent: `calculate`
- Modul: Multiplikation
- Tool: Calculator
- Output: `17 mal 38 ergibt 646.`
- Trace: vollständig mit Versionen

## Architekturidee (konzeptionell)

Eingabe -> Analyse -> Routing -> Modul -> Tool -> Verifikation -> Template -> Trace -> Antwort

## Offene Punkte

- Bewertungsschwellen für Confidence je Verarbeitungsschritt.
- Regeln für Mehrsprachigkeit in frühen Versionen.
