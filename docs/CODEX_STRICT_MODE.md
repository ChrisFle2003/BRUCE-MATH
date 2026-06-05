# CODEX_STRICT_MODE

## Zweck

Diese Regeln sichern, dass BRUCE-CORE strikt, nachvollziehbar und deterministisch aufgebaut wird.

## Betriebsregeln

- Analysiere zuerst das Repository.
- Baue klein, testbar und schrittweise.
- Keine grossen Architekturwechsel ohne Kontextverstaendnis.
- Keine unnötigen Features.
- Keine unnötigen Dependencies.
- Kein LLM-first-Core.
- Kein `eval` fuer Formeln oder Rechenwege.

## Daten- und Versionsregeln

- Keine stille Ueberschreibung von Modulen, Formeln oder Templates.
- Jede Aenderung erzeugt eine neue Version.
- Alte Versionen bleiben referenzierbar.
- Jede Antwort braucht einen Trace.

## Sicherheitsregeln

- Bei Unsicherheit: dokumentieren statt raten.
- Bei fehlender Grundlage: Safe Shutdown.
- Draft/Experimental-Module nicht fuer verifizierte Antworten verwenden.

## Dokumentationspflicht

- Unklarheiten unter `Offene Punkte` dokumentieren.
- Entscheidungen knapp begruenden.
- Scope diszipliniert halten (kein ungeplanter Infrastruktur-Ausbau in Phase 1).
