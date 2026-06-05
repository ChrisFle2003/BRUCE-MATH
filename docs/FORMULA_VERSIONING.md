# FORMULA_VERSIONING

## Warum Versionierung

BRUCE arbeitet deterministisch und auditierbar. Damit Ergebnisse reproduzierbar bleiben,
muessen fachliche Komponenten explizit versioniert werden.

Grundidee:
- keine stille Ueberschreibung
- jede relevante Aenderung erzeugt eine neue Version
- Traces dokumentieren die verwendeten Versionen
- aeltere Versionen bleiben nachvollziehbar

## Was versioniert werden muss

- Formeln
- Rechenwege
- Rewrite Rules
- Parser-Profile
- Sequence-Pattern-Logik
- Templates
- Wissensmodule

## Grundregel (FORMULA_VERSIONING_RULE)

- Keine stille Ueberschreibung.
- Jede relevante Aenderung bekommt eine neue Version.
- Jede Antwort verweist im Trace auf die verwendeten Versionen.
- Alte Versionen bleiben reproduzierbar dokumentiert.

## Beispiele fuer Komponenten-Versionen

- `expression_parser_basic@v1`
- `expression_parser_parentheses@v2`
- `sequence_pattern_v2@v2`
- `rewrite_rules_mvp@v1`
- `rewrite_one_pass_mvp@v1`
- `rewrite_n_passes_mvp@v1`
- `algebra_simplifier_mvp@v1`
- `additive_identity_right@v1`
- `multiplicative_zero_left@v1`
- `future_rewrite_rules_v1@v1`

## Scope dieser Mission

Diese Mission baut nur ein kleines, statisches MVP-Modell.

Bewusst nicht enthalten:
- keine Datenbank
- kein Migrationssystem
- kein Package-Registry-System
- kein komplexes Semantic-Versioning-Framework

## Aktuelle technische Basis

- `bruce/versioning.py` enthaelt ein kleines Dataclass-Modell `BruceComponentVersion`.
- Kernversionen sind explizit als statische Referenzen hinterlegt.
- Expression- und Sequence-Analyse geben `component_versions` im Ergebnis und in `trace` aus.
- Rewrite-Analyse gibt ebenfalls `component_versions` aus und dokumentiert Regelversionen im Trace.
- One-Pass-Rewrite-Profil ist separat als `rewrite_one_pass_mvp@v1` versioniert.
