# Ziel 60 %: Ablauf und Stand (seit 25.12.2026)

Auftrag Nutzer: siehe log/regeln.md, oberste Punkte. Ziel pro Kanal: 60 % «Bis zum Ende angesehen». Gemessen wird NUR über die Aufrufe, OHNE Browser und ohne YouTube Studio (Nutzer 25.12.2026, 21:22: «anhand der Views ohne Browser, so wie du es berechnet hast»). Umrechnung aus den eigenen Zahlen: 60 % entspricht rund 3'000 Aufrufen im Median, unter 60 % bleiben Shorts bei 1'000 bis 1'200. Kanal gilt als geschafft, wenn der Median der letzten 8 Shorts (jeder mind. 24 h alt) ab 2'500 liegt; Gzim bestätigt den Prozentwert dann einmal selbst im Studio. Spot It Fast ist fertig und wird nie angefasst.

## Ablauf pro Tag
1. Alter und Aufrufe aller Test-Shorts holen (log/scheduled.json, youtube_id oder `tools/warteschlange.py zeigen`; Aufrufe live mit TubeAlfred youtube_videos_batch, Listen von TubeAlfred zeigen oft falsche 0).
2. Nie den Browser auf dem PC benutzen. Schickt Gzim Studio-Zahlen von sich aus, gehen sie den Aufrufen vor. Die Google-Abfrage (engagedViews/views) liegt bis 15 Punkte zu tief und kommt 1 bis 2 Tage später: nur als Vergleich zwischen Formaten desselben Kanals.
3. Pro Format nach der ENTSCHEIDREGEL in log/regeln.md entscheiden. Ab 2 Shorts desselben Formats, jeder mindestens 12 Stunden alt: beide unter 1'000 = wechseln. Sonst bis 4 Shorts abwarten. Unter 1'000 nach 12 h wird nicht mehr besser (Nutzer 26.12.).
4. Behalten: weiter so. Unklar: 4 weitere. Wechseln: nächste Idee aus der Liste unten als neues Modul bauen (Kontaktblatt prüfen: erstes Bild sofort klar, untere 20 % frei, nichts abgeschnitten), in produce.py ZIEL60 eintragen, state.json, videodb.py Variante.
5. Bauen höchstens 2 Tage voraus: `tools/bauen60.py NUMMER:KANAL:TAG:SLOT`, dann `tools/probe_rein.py /tmp/neu60/...json` (Warteschlange über Drive). probe_rein.py merkt alte Postiz-Posts nur, wenn die Postiz-Liste als Datei vorliegt: Pfad dort anpassen (postsListTool mit _save_result_to_file). Danach `tools/lager.py ohne TAG KANAL HH:MM` für alte Reserve-Videos.
6. Nur Termine ändern, deren Video noch NICHT bei YouTube liegt (Warteschlange «wartet» oder noch in Postiz). Was «oben» ist, läuft aus.
7. Tabelle «Stand» nachführen, log/changes.md, committen, pushen.

## Stand
| Kanal | Format (Modul) | Seit | Shorts | Ergebnis | Entscheid |
|---|---|---|---|---|---|
| Pick A Country | country_doppel (3 von 4), country_acht (1 von 4, seit 25.12.) | 26.12. | 0 | offen | 27.12. abends |
| Pick A Marble | marble_mal (26.: 2, ab 27.: 3 von 4), plinko_sofort (1 von 4 ab 27.) | 26.12. | 0 | offen | 28.12. |
| Track The Ball | kugel_folgen | 25.12. 21:50 UTC | 0 | offen | 27.12. abends |
| Pick A Kingdom | kingdom_karte (2 pro Tag) | 25.12. 21:30 UTC | 0 | offen | 27.12. abends |
| The Bounce Lab | bounce_mehr | 25.12. 21:00 UTC | 0 | bisher 56–66 % | 28.12. |
| Pixel Cut | pixelcut_viel (1 bis 2 von 4), pixelcut_glow 56 % | 25.12. 20:00 UTC | 0 | offen | 28.12. |
| Brain Weather | missing «What's Missing» | 24./25.12. | 3 | 2 über 1'000 | sobald 2 Shorts 12 h alt sind |
| Which Is More, Two Paths | laufen bis 30.12. | | | 0–9 Aufrufe, YouTube spielt nicht aus | 30.12., siehe changes.md |

## Nächste Ideen (Reihenfolge, nur Bausteine die bei uns wirken: Aufgabe in 1 Sekunde klar, Timer, Verdoppeln, Zähler)
- Country: (1) Turnier-Serie zurück («Can Italy Defend The Title?» 23.12. hatte 3'068 Aufrufe), (2) «Which flag is wrong?» Raster mit einer falschen Flagge, 3 Runden, (3) Flagge aus Pixeln erraten.
- Marble: (1) Hunderte Kugeln ab Bild 1, welches Fach wird am vollsten, (2) «Which path reaches the cup?» 3 Bahnen, 3 Runden, (3) eine andersfarbige Murmel im Gewimmel finden.
- Track The Ball: (1) 2 Kugeln gleichzeitig verfolgen, (2) Zahl kurz sehen, dann verdeckt: wo war die 7?, (3) welche Kugel ist schneller?
- Kingdom: (1) nur USA oder nur Südamerika, je nachdem was besser läuft, (2) «Which state is missing?» Karte mit Lücke, 3 Runden, (3) Karte füllt sich nach Farbe, wer hat mehr Fläche?
- Bounce: (1) «1 bis 10'000 in 10 Sekunden» mit grossem Zähler, (2) mehr «zwei Farben», falls diese Fassung vorne liegt.
- Pixel Cut: (1) nur Tiere und Essen, weil am besten, (2) Aufdecken durch Radieren, (3) 2 Bilder: welches ist es?
- Brain Weather: (1) Räume statt Emojis, (2) Wendung am Schluss.
Verboten: fremde Vorbilder kopieren, geschützte Figuren, Politik, laufende Kriege.
