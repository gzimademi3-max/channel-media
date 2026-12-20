---
name: yt-retention
description: Liest die Zuschauerbindung (CSV-Export oder Screenshot aus YouTube Studio) von Shorts und langen Videos und zeigt, an welcher Stelle die Leute wegklicken und was man ändern soll.
---

# yt-retention

Nach der Idee von Jake Schincariol (youtube-agent-skill, MIT, siehe LICENSE), angepasst für Shorts, deutsche Zahlenformate und Simulationsvideos ohne Sprecher.

## Ablauf

1. Braucht: CSV aus Studio (Video, Analytics, Interaktion, Zuschauerbindung, Download) oder einen Screenshot der Kurve, dazu die Videolänge in Sekunden. Fehlt die Länge, über die Videodaten nachschauen oder fragen.
2. Bei einer CSV:

```bash
python3 retention.py kurve.csv --dauer 28
python3 retention.py gut.csv schwach.csv --dauer 28,31        # Vergleich
python3 retention.py kurve.csv --dauer 487 --ablauf ablauf.txt # Zeilen wie "0:51 Group B"
```

3. Bei einem Screenshot: Werte an 8 bis 12 Stellen ablesen, als ungefähr kennzeichnen, als CSV (Position in %, Bindung in %) speichern und gleich auswerten.
4. Zu jeder Absprungstelle das Bild im Video ansehen (ffmpeg -ss), falls die Datei da ist. Erst dann eine Ursache nennen, und sie als Vermutung kennzeichnen.

## Drei verschiedene Probleme

- **Einstieg**: Verlust in den ersten 3 Sekunden (Shorts) oder 30 Sekunden (lange Videos). Lösung: erstes Bild, erster Text, frühere Handlung.
- **Absprungstelle**: ein einzelner steiler Abfall. Etwas Bestimmtes passiert dort: Pause, Wiederholung, Ergebnis zu früh klar.
- **Gleichmässiger Verlust** in der Mitte: zu langsam oder zu lang. Lösung: kürzen.

Anstiege über die Zeit oder Werte über 100 % bedeuten bei Shorts meist, dass Leute das Video nochmals schauen.

## Ergebnis

Den grössten Verlust nennen und **eine** Änderung vorschlagen, nicht fünf. Ist die Kurve gut, das sagen. Ein einzelnes Video beweist nichts: Änderungen als Test gegen das bisherige Format vorschlagen. Bei wenigen Aufrufen (unter etwa 100) warnen, dass die Kurve Zufall sein kann. Keine Zahl erfinden. Nichts veröffentlichen.
