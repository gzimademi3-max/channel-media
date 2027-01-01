# Ziel 60 %: Ablauf und Stand (seit 25.12.2026)
**ÜBERHOLT seit 01.01.2027: Es gilt die 4-SHORTS-REGEL in log/regeln.md, Stand in data/runden.json. Diese Datei nur noch zum Nachschlagen.**

Auftrag Nutzer: siehe log/regeln.md, oberste Punkte. Ziel pro Kanal: 60 % «Bis zum Ende angesehen». Gemessen wird NUR über die Aufrufe, OHNE Browser und ohne YouTube Studio (Nutzer 25.12.2026, 21:22: «anhand der Views ohne Browser, so wie du es berechnet hast»). Umrechnung aus den eigenen Zahlen: 60 % entspricht rund 3'000 Aufrufen im Median, unter 60 % bleiben Shorts bei 1'000 bis 1'200. Kanal gilt als geschafft, wenn der Median der letzten 8 Shorts (jeder mind. 24 h alt) ab 2'500 liegt; Gzim bestätigt den Prozentwert dann einmal selbst im Studio. Spot It Fast ist fertig und wird nie angefasst.

**Seit 26.12.2026, 15:41: Kanal für Kanal mit Gzim im Chat, keine automatischen Läufe mehr. Der Ablauf unten gilt nur noch als Anleitung, wenn Gzim einen Kanal bespricht. «Entscheid frühestens» = Zeitpunkt, ab dem genug Zahlen da sind.**

## Ablauf pro Tag
1. Alter und Aufrufe aller Test-Shorts holen (log/scheduled.json, youtube_id oder `tools/warteschlange.py zeigen`; Aufrufe live mit TubeAlfred youtube_videos_batch, Listen von TubeAlfred zeigen oft falsche 0).
2. Nie den Browser auf dem PC benutzen. Schickt Gzim Studio-Zahlen von sich aus, gehen sie den Aufrufen vor. Die Google-Abfrage (engagedViews/views) liegt bis 15 Punkte zu tief und kommt 1 bis 2 Tage später: nur als Vergleich zwischen Formaten desselben Kanals.
3. Pro Format nach der ENTSCHEIDREGEL in log/regeln.md entscheiden. Ab 2 Shorts desselben Formats, jeder mindestens 12 Stunden alt: beide unter 1'000 = wechseln. Sonst bis 4 Shorts abwarten. Unter 1'000 nach 12 h wird nicht mehr besser (Nutzer 26.12.).
4. Behalten: weiter so. Unklar: 4 weitere. Wechseln: nächste Idee aus der Liste unten als neues Modul bauen (Kontaktblatt prüfen: erstes Bild sofort klar, untere 20 % frei, nichts abgeschnitten), in produce.py ZIEL60 eintragen, state.json, videodb.py Variante.
5. Bauen höchstens 2 Tage voraus: `tools/bauen60.py NUMMER:KANAL:TAG:SLOT`, dann `tools/probe_rein.py /tmp/neu60/...json` (Warteschlange über Drive). probe_rein.py merkt alte Postiz-Posts nur, wenn die Postiz-Liste als Datei vorliegt: Pfad dort anpassen (postsListTool mit _save_result_to_file). Danach `tools/lager.py ohne TAG KANAL HH:MM` für alte Reserve-Videos.
6. Nur Termine ändern, deren Video noch NICHT bei YouTube liegt (Warteschlange «wartet» oder noch in Postiz). Was «oben» ist, läuft aus.
7. Tabelle «Stand» nachführen, log/changes.md, committen, pushen.

## NEU AB 26.12.2026, 17:00 UTC: Nico und Otto (gilt vor allen Tabellen unten)
Alle Shorts dieser Kanäle kommen aus tools/teamfiguren.py. Die alten Formate ohne Figuren laufen nur noch aus, was schon bei YouTube liegt.
| Kanal | Schlüssel | Spiel darunter | Erste Shorts (UTC) | Entscheid frühestens |
|---|---|---|---|---|
| Pick A Kingdom | team_kingdom | kingdom_karte, nur Südamerika | 26.12. 17:00, 21:30 | 27.12. 10:05 Zürich |
| Track The Ball | team_trackball | kugel_folgen | 27.12. 12:00, 17:30 | 28.12. 10:05 |
| Brain Weather | team_brainweather | missing | 26.12. 18:00, 22:30 | 27.12. 23:05 |
| Pick A Marble | team_marble | marble_faecher | 26.12. 18:30, 21:40 | wenn oben, 27.12. 23:05 |
| Pick A Country | team_country | country_doppel | 27.12. 13:00, 19:00 | 28.12. 10:05 |
| Pixel Cut | team_pixelcut | pixelcut_viel | 26.12. 20:00, 21:10 | 27.12. 23:05 |
| The Bounce Lab | team_bounce | bounce_mehr | 26.12. 21:00, 27.12. 08:40 | 27.12. 23:05 |
Studio-Werte 26.12. 15:30 (Bounce): zwei Farben 58,4 % angesehen, 3 zurück 45,3 % (gestrichen). Nächste Idee, um zwei Farben über 60 % zu bringen: die zwei Bälle in den ersten 1,5 Sekunden gross und beschriftet zeigen.
Laeuft als Test nur in bounce 22 (27.12. 14:20, GROSS in bounce_mehr.py); nicht ausweiten ohne Ja von Gzim.
Vergleich: gleiche Spiele ohne Figuren nach 12 h: Pixel Cut 989, Country 975, Kingdom 834, Track 676, Bounce 600, Brain Weather 1'029 bis 1'094.
Gzim hat am 26.12. um 11:44 alle alten geplanten Videos im Studio gelöscht (ausser Spot It): data/pause_2026-12-26_bei_youtube.json gilt nicht mehr, alle Termine sind frei. Track und Country hatten am 26.12. schon 4 Uploads (Tagesgrenze, zurückgesetzt um 09:00 Zürich), darum starten sie am 27.12.

## Stand
| Kanal | Format (Modul) | Seit | Shorts | Ergebnis | Entscheid |
|---|---|---|---|---|---|
| Pick A Country | country_doppel (3 von 4), country_acht (1 von 4, seit 25.12.) | 26.12. | 0 | offen | 27.12. abends |
| Pick A Marble | plinko: GEWECHSELT 26.12. (546, 895, 850, 838). Jetzt marble_mal (2 am 26., 3 am 27.), plinko_sofort (27. und 28., je 1), marble_faecher «Welches Fach ist zuerst voll?» (3 am 28.) | 26.12. | 1 (zu jung) | offen | marble_mal 27.12. 10:05 |
| Track The Ball | kugel_folgen | 25.12. 21:50 UTC | 0 | offen | 27.12. abends |
| Pick A Kingdom | kingdom_karte (2 pro Tag) | 25.12. 21:30 UTC | 0 | offen | 27.12. abends |
| The Bounce Lab | bounce_mehr | 25.12. 21:00 UTC | 0 | bisher 56–66 % | 28.12. |
| Pixel Cut | pixelcut_viel (1 bis 2 von 4), pixelcut_glow 56 % | 25.12. 20:00 UTC | 0 | offen | 28.12. |
| Brain Weather | missing «What's Missing» | 25.12. | 4 | 1'029, 1'094, 1'077, 624 | 4 WEITERE (die vom 26.12., schon eingeplant), Entscheid 27.12. 10:05 oder 23:05 |
| Which Is More, Two Paths | laufen bis 30.12. | | | 0–9 Aufrufe, YouTube spielt nicht aus | 30.12., siehe changes.md |

## Nächste Ideen (Reihenfolge, nur Bausteine die bei uns wirken: Aufgabe in 1 Sekunde klar, Timer, Verdoppeln, Zähler)
- ZUERST NEHMEN (Nischensuche 26.12., Projekt-Dokument claude/nischen/nischensuche-2026-12-26.md): Marble und Kingdom mit GEBURTSMONATEN (12 Murmeln bzw. 12 Gebiete mit JAN bis DEC, «Find your birth month»), Country mit GEOGRAFIE-VERGLEICHEN (echte Karten und Zahlen, «How many … fit into …?», jede Zahl aus geprüfter Quelle, Quelle klein im Bild). Eigene Gestaltung, keine Vorlage nachbauen.
- Country: (1) Turnier-Serie zurück («Can Italy Defend The Title?» 23.12. hatte 3'068 Aufrufe), (2) «Which flag is wrong?» Raster mit einer falschen Flagge, 3 Runden, (3) Flagge aus Pixeln erraten.
- Marble: (1) gebaut am 26.12. als marble_faecher, (2) «Which path reaches the cup?» 3 Bahnen, 3 Runden, (3) eine andersfarbige Murmel im Gewimmel finden.
- Track The Ball: (1) 2 Kugeln gleichzeitig verfolgen, (2) Zahl kurz sehen, dann verdeckt: wo war die 7?, (3) welche Kugel ist schneller?
- Kingdom: (1) nur USA oder nur Südamerika, je nachdem was besser läuft, (2) «Which state is missing?» Karte mit Lücke, 3 Runden, (3) Karte füllt sich nach Farbe, wer hat mehr Fläche?
- Bounce: (1) «1 bis 10'000 in 10 Sekunden» mit grossem Zähler, (2) mehr «zwei Farben», falls diese Fassung vorne liegt.
- Pixel Cut: (1) nur Tiere und Essen, weil am besten, (2) Aufdecken durch Radieren, (3) 2 Bilder: welches ist es?
- Brain Weather: (1) Räume statt Emojis, (2) Wendung am Schluss.
Verboten: fremde Vorbilder kopieren, geschützte Figuren, Politik, laufende Kriege.

## Alle Tests und wer sie auswertet (Aufrufe Stand 26.12.2026, 10:10)
Zeiten UTC. «2. Short 12 h» = ab dann darf nach der 12-Stunden-Regel entschieden werden (2 Shorts beide unter 1'000 = wechseln).
| Test | Kanal | Shorts bisher (Aufrufe) | 2. Short 12 h | Wertet aus |
|---|---|---|---|---|
| bounce_mehr (verdoppelt) | Bounce | 25.12. 21:00: 620; 26.12. 08:40: zu jung | 26.12. 20:40 | Ziel 60 % |
| pixelcut_viel (126 Schnitte) | Pixel Cut | 25.12. 20:00: 989; 26.12. 08:00: 30 (zu jung) | 26.12. 20:00 | Ziel 60 % |
| country_acht (8 Flaggen) | Country | 25.12. 21:20: 976; 26.12. 08:20: zu jung | 26.12. 20:20 | Ziel 60 % |
| country_doppel | Country | ab 26.12. 13:00 | 27.12. 07:00 | Ziel 60 % |
| kingdom_karte | Kingdom | 25.12. 21:30: 834; 26.12. 08:10: zu jung | 26.12. 20:10 | Ziel 60 % |
| kugel_folgen | Track The Ball | 25.12. 21:50: 680; 26.12. 08:50: zu jung | 26.12. 20:50 | Ziel 60 % |
| marble_mal | Marble | ab 26.12. 08:30 | 27.12. 00:40 | Ziel 60 % |
| plinko_sofort | Marble | ab 27.12. 12:40 | 29.12. 09:40 | Ziel 60 % |
| plinko (Where Will It Land?) | Marble | 25.12.: 546, 895, 850, 838 | reif: GEWECHSELT am 26.12. | erledigt. 26.12. 18:30 und 21:40 laufen aus; 29.12. liegen noch 3 alte (08:30, 12:40, 21:40, «wartet»), am 27.12. mit dem besten Marble-Format ersetzen |
| marble_faecher (welches Fach zuerst 100) | Marble | ab 28.12. 08:30 | 29.12. 00:40 | Ziel 60 % |
| missing (What's Missing) | Brain Weather | 25.12.: 1'029, 1'094, 1'077, 624 | reif: über 1'000, keiner über 2'000 = 4 weitere (26.12.), dann neu entscheiden | Ziel 60 % |
| wim_menge, piece | Which Is More, Two Paths | 0 Aufrufe (YouTube spielt nicht aus) | – | Ziel 60 % am 30.12. (changes.md 25.12. 14:49) |
| HELL (alt, fertig eingeplant) | Marble, Bounce, Kingdom, Country | – | – | nur Zahlen im Bericht 27.12./30.12. |
| Kingdom 2 pro Tag | Kingdom | – | – | Bericht 03.01. (nur Zahlen) |
| Instagram neuer Stil | Instagram | – | – | Bericht 06.01. |
ÜBERHOLT durch Ziel 60 %: Bounce-Auswertung «verdoppelt/wächst» 03.01. und PROBE-Entscheid 07.01. (viel, acht, sofort) – das entscheidet jetzt die 12-Stunden-Regel. Track The Ball «hell» ab 07.01. (produce.py AB_TEST) nicht mehr starten, solange kugel_folgen oder eine Nachfolge-Idee läuft.

## Läufe (eingerichtet 26.12.2026)
- «Ziel 60 %»: täglich 10:05 und 23:05 Zürich (bis 25.12. 19:11). 23:05 erfasst die Shorts von Morgen und Mittag, 10:05 die vom Abend. Nach dem 21:37-Lauf, damit dessen Sperre (lock) weg ist.
- 21:37-Lauf: prüft, produziert Spot It, Berichte. Baut KEINE Tests (Sonntag Punkt G4 entfällt, Tests macht nur «Ziel 60 %»).
- Wechsel wirken erst auf Termine, die noch «wartet» sind (Warteschlange lädt rund 36 h vorher zu YouTube).
