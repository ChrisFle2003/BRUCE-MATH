# CLI_GOAL_SEARCH

## Interne CLI-Struktur

Die CLI ist in `bruce/cli/` aufgeteilt:

- `args.py`: Parseraufbau, lokalisierte Texte, Konfliktpruefung
- `modes.py`: deterministischer Modus-Dispatch
- `renderers.py`: Textausgabe je Modus
- `trace_io.py`: Trace-Persistenz fuer mode-spezifische Ergebnisobjekte

`bruce/__main__.py` ist nur noch ein duenner Einstiegspunkt.

## Aktivierung

Goal Search ist explizit und separat vom klassischen Pfad:

```bash
python3 -m bruce "rechne von 1 bis 15" --goal-search
```

Ohne `--goal-search` bleibt die klassische Mathe-Pipeline unveraendert.

## Optionen

- `--solution-policy first|shortest|all|time_limited`
- `--max-solutions N`
- `--max-steps N`
- `--max-visited-states N`
- `--time-limit-seconds N`
- `--time-limit-minutes N`
- `--output-format text|json`

Konfliktregel:

`--time-limit-seconds` und `--time-limit-minutes` duerfen nicht gleichzeitig gesetzt sein.

## Beispiele

Erste Loesung:

```bash
python3 -m bruce "rechne von 1 bis 15" --goal-search --solution-policy first
```

Kuerzester Weg:

```bash
python3 -m bruce "rechne von 1 bis 15" --goal-search --solution-policy shortest
```

Alle Wege innerhalb Grenzen:

```bash
python3 -m bruce "rechne von 1 bis 15" --goal-search --solution-policy all --max-steps 2 --max-solutions 20
```

JSON:

```bash
python3 -m bruce "rechne von 1 bis 15" --goal-search --output-format json
```

## Vollstaendigkeit

`all` bedeutet nicht mathematisch unendlich viele Wege.
Es bedeutet: alle gefundenen Wege innerhalb gesetzter Grenzen.

Bei Limits wird `partial` mit `complete=false` dokumentiert.
