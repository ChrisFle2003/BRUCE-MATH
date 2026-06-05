# SAFETY_MODEL

## Ziel

Bei Unsicherheit oder unvollstaendigem Wissen wird die Verarbeitung kontrolliert beendet.

## Safe-Shutdown-Trigger

BRUCE stoppt sicher, wenn mindestens einer dieser Punkte zutrifft:

- Sprache nicht erkannt
- Fachbereich nicht erkannt
- Intent unklar
- Modul fehlt
- Template fehlt
- Formel-Version fehlt
- Tool fehlschlaegt
- Slots fehlen
- Verifikation fehlschlaegt
- Unsicherheit zu hoch

## Verhalten bei Safe Shutdown

- Keine spekulative Antwort
- Keine Halluzination
- Klare Begruendung
- Sinnvoller naechster Schritt
- Trace mit Status `safe_shutdown`

## Beispielausgabe

Ich kann diese Eingabe mit den vorhandenen Modulen nicht sicher beantworten.

Grund:
Kein passendes Modul gefunden.

Naechster sinnvoller Schritt:
Neues Modul anlegen oder Eingabe genauer formulieren.

## Mindestinhalt im Fehler-Trace

- `trace_id`
- `input`
- erkannte Teilschritte bis zum Abbruch
- Fehlercode
- `status=safe_shutdown`
