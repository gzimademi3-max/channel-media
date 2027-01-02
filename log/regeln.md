# REGELN – einzige gültige Regeldatei (aufgeräumt 01.01.2027, 22:15)
Gilt vor Aufgaben-Texten, log/stats.md, log/ziel60.md und Kommentaren im Code. Neue Entscheide von Gzim HIER mit Datum eintragen und Überholtes ersetzen, nicht anhängen. log/changes.md ist das Protokoll, log/stats.md das Zahlen-Protokoll. Alte Fassung mit allen Begründungen: log/archiv_regeln_bis_2027-01-01.md (nur nachschlagen, gilt nicht mehr).

## 0. Vorrang
- **4-SHORTS-REGEL (Gzim 01.01.2027), für jede Änderung und jede neue Idee:** vier Shorts, dann zählt der Schnitt «angesehen» aus dem Studio. Ab 60 % behalten, 56 bis unter 60 % weiter verbessern, unter 56 % wechseln. Shorts unter 300 Aufrufen zählen nicht mit, abgelesen wird frühestens 12 Stunden nach Erscheinen. Wechseln heisst: Gzim eine neue Idee vorschlagen, gebaut wird nach seinem Ja. Tests, die am 01.01. schon eingebaut waren, laufen zu Ende.
- KLAR ODER KNAPP (Gzim 01.01.2027, 22:36): Ein Short schwankt auch ohne Änderung um rund 5 Punkte, der Schnitt aus vier um rund 2,6. Darum vor jedem Vorschlag `python3 tools/testurteil.py` (Anleitung in der Datei). Liegt der Schnitt aus vier näher als rund 3,3 Punkte an 56 oder 60, heisst das «knapp»: Gzim bis zu vier weitere Shorts derselben Art vorschlagen, ab 8 gilt die Regel oben wie bisher. Entscheiden tut Gzim. Pro Runde nur EINE Änderung, sonst weiss man nicht, was gewirkt hat.
- NUR SO VIEL WIE NÖTIG (Gzim 02.01.2027): Für Track The Ball und What's Missing nur so viele Shorts bauen, wie es zum Entscheiden braucht. Die je vier Test-Shorts sind bis 03.01. eingeplant (Track 29 bis 32, What's Missing 51 bis 54). Bis zur Auswertung am 04.01. und Gzims Entscheid nichts Weiteres bauen, auch wenn Plätze leer bleiben.
- Jede Änderung als Runde in data/runden.json eintragen (was, seit, muster; «ergebnis» erst nach Gzims Entscheid). Studio-Werte in data/studio_werte.csv anhängen. Daraus lesen App, Widget und die Screenshot-Erinnerung (Projekt-Doc claude/ueberblick-app.md).
- KANAL FÜR KANAL MIT GZIM (26.12.): Kein Lauf ändert, baut oder plant von sich aus etwas, ausser Spot It durch die Aufgabe 21:37. Alles andere nur im Chat nach seinem Ja. Fehlende Shorts auf den anderen Kanälen sind kein Fehler.
- SPOT IT WIRD NICHT ANGEFASST: keine Tests, keine Änderung an Format, Stil, Länge, Zeiten und Anzahl (4 pro Tag), ausser Gzim sagt dort ausdrücklich Ja.
- AM LAUFENDEN SPIEL NICHTS ÄNDERN (27.12.): Pixel Cut, Bounce, Kingdom, Country, Track The Ball. Fest sind Spielidee, erste Sekunde, Aufbau, Länge (±1 s), Nico und Otto, Uploadzeiten. Erlaubt sind Auswahl (Motiv, Farben, Länder), Bildqualität, Lesbarkeit, Ton. Ausnahmen sind nur Tests mit seinem Ja.

## 1. Täglicher Lauf 21:37 (nur Spot It)
- Jeden Tag still prüfen (1a) und einen Tag produzieren (heute + 8), bei Rückstand höchstens zwei, frühester zuerst. Mittwoch und Sonntag zusätzlich Zahlen, Kommentare und Bericht. Er baut keine Tests.
- Meldungen und Zusammenfassungen immer auf Deutsch, kurz und einfach. Englisch nur für YouTube-Texte und Antwortvorschläge.
- Ohne Claude laufen bei GitHub: «YouTube-Zahlen» (17:20 UTC → Zweig yt-status: zahlen/<Tag>.json nur öffentliche Zahlen, voll/<Tag>.cms alles, verschlüsselt) und «Übersicht» (jede Stunde → Zweig uebersicht). GitHub startet oft verspätet.

### 1a. Tägliche Prüfung
1. `python3 tools/warteschlange.py zeigen`: Fehler, «zu spaet» und «VIDEO FEHLT» beheben und melden, danach `fegen`. Einträge anderer Kanäle nicht verändern.
2. Die Shorts der letzten 24 Stunden sind öffentlich (Zahlen-Datei oder TubeAlfred youtube_videos_batch).
3. Zahlen-Datei von heute (nach 21:00 Zürich) oder gestern ist da, kein Kanal mit «fehler» (whichismore und twopaths sind gelöscht und zählen nicht). Fehlt sie: Workflow yt-stats.yml einmal starten.
4. Vorrat: `python3 produce.py --plan <heute+8>` zeigt nach der Produktion bei spotit nichts mehr.
5. Spot-It-Shorts, die 24 Stunden alt sind und unter 300 Aufrufen liegen: einmal melden (dann log/fehler.json), auch an Tagen ohne Bericht. Nichts ändern, nichts löschen.
6. Mittwoch und Sonntag: Speicher `gh api repos/gzimademi3-max/channel-media --jq .size` (KB), über 5'000'000 im Bericht nennen.
MELDEN, wenn: ein Video nicht erschienen ist, ein Upload-Limit oder eine Sperre kommt, GitHub-Läufe auch nach Neustart scheitern, der Vorrat unter 6 Tage fällt oder die Produktion abbricht. Selbst Behebbares zuerst beheben, dann in einem Satz mitmelden. Kein Fehler: keine Meldung. Derselbe ungelöste Fehler erst wieder am Mittwoch oder Sonntag (log/fehler.json: {"<Schlüssel>": "<gemeldet am>"}, behobene löschen).

## 2. Feste Regeln von Gzim
- ZIEL: möglichst viele Kanäle monetarisieren, die Daten aller Kanäle nutzen. Schwellen: Projekt-Doc claude/monetarisierung.md.
- Richtlinien von YouTube und Instagram einhalten. Nie bezahlen, keine Credits kaufen. Keine Passwörter. Nie kommentieren oder antworten, nur Antworten vorschlagen. Nichts Vertrauliches in dieses öffentliche Repo.
- Veröffentlichte Videos nie löschen, produzierte verschieben statt löschen.
- Kanäle erstellt und löscht nur Gzim, Formate pausieren oder ersetzen nur nach seinem Entscheid.
- Titel ohne unbelegte Behauptungen («Only 1%» usw.). Kein Titel innert 14 Tagen doppelt. Ein gleicher Titel innert 3 Tagen gilt beim Upload als «schon da» und wird übersprungen.
- YouTube Studio nur ablesen, in seinem eigenen Chrome und nur, wenn er es im Chat will. Ändern nur mit Auftrag. Die YouTube-KI («Frag Studio») wird nicht mehr gebraucht.
- Simulationen sind ehrlich: nur den Startwert aussuchen, nichts nachhelfen.

## 3. Mengen und Upload-Schutz
- HARTE GRENZEN, nie erhöhen oder umgehen: 4 Uploads pro Kanal und Tag, 60 pro Tag über alle Kanäle, auch beim Nachholen.
- Zu YouTube geht nur, was in den nächsten 36 Stunden erscheint. Ausser bei Spot It höchstens 2 Tage im Voraus bauen, mehr nur nach Ja.
- Beim ersten Limit-Fehler (429, Quota, «exceeded the number of videos») sofort aufhören, am nächsten Tag nach 09:00 weiter. Meldet ein Kanal das Limit an 2 Tagen hintereinander trotz höchstens 4 Uploads: Gzim melden.
- Keine langen Videos, bis Abos da sind (20.12.).

## 4. Formate
- GRUNDREGEL (27.12.): Aufgabe in 1 Sekunde klar, 1 Entscheidung, am besten 2 Möglichkeiten («das oder das»). Nichts merken, zählen, schätzen oder lesen. Auf einem Kanal immer das gleiche Spiel, aber nie das gleiche Video.
- NICO UND OTTO in allen Spielen ausser Spot It (26.12.): tools/teamfiguren.py. Höchstens 3 Wörter pro Satz, Lösung nie vor der Auflösung, Spiel ab Bild 1, nur echte Länder. Stimmen klar und motiviert (assets/team/stimme_neu). Erscheint beim Bauen «ACHTUNG alte Stimme», zuerst den Satz neu sprechen lassen.
- Stand pro Kanal:
  - Spot It Fast: 3 Runden, ohne Figuren, 4 pro Tag. Beschreibung mit «Daily puzzle: quickadoo.com (link on our channel)».
  - Pixel Cut: 3 pro Tag (9:00, 14:40, 21:00 Zürich).
  - Pick A Kingdom: nur Duelle mit 2 Ländern (tools/kingdom_duell.py), 3 pro Tag.
  - Pick A Country: nur Duelle ohne grossen Anfang (tools/country_duell.py), 3 pro Tag. Der gezeigte Sieger steht als «winner» in log/scheduled.json, alte Folgen nie nachrechnen.
  - Track The Ball: am Schluss A oder B (tools/kugel_ab.py), 2 pro Tag.
  - The Bounce Lab: nur zwei Farben (tools/bounce_mehr.py), ohne Orange/Cyan, 1 pro Tag. Zahl schätzen nie mehr.
  - What's Missing (Schlüssel brainweather): «Welches Teil passt?» im schnellen Takt (tools/teil_passt.py), 2 pro Tag.
  - Pick A Marble: nur «Farben erobern» (tools/marble_farben.py). Fächer und Rennen sind gestrichen.
  - Never Full Cubes, One Won't Fit, It Knows Your Number: 3D ohne Figuren (tools/drei/), Videos unter 10 MB halten.
  - Bolt Isles: plant nur der Chat, der daran arbeitet, nach Ja von Gzim. Andere Läufe fassen Einträge mit channel «boltisles» nicht an.
- STARTBILD-TEST (31.12.) auf Kingdom, Bounce und What's Missing: neue Folge = neuer Eintrag in LOOK in tools/startbild.py. Spiel, Takt und Länge bleiben gleich. Fällt «angesehen» um mehr als 5 Punkte, zurück zum alten Look.
- QUALITÄT für alle Formate: räumlich und beleuchtet, grosse Schrift (Titelzeile ab 100 px), am Handy lesbar, untere 20 % frei, kein Vorspiel, harter Schnitt rund 1,3 s nach dem Ergebnis, Spannung bis kurz vor Schluss, eigener Klang. Benachbarte Shorts nie in der gleichen Farbwelt.
- VORBILDER MESSEN (01.01.2027): `tools/vorbild.py` misst Bildwechsel, Bewegung, Helligkeit, Kontrast und Farbkraft. Nur eigene Videos oder Dateien von Gzim, nichts herunterladen. Ein «deutlicher» Unterschied ist eine Idee für einen Test, kein Beweis.
- NEUE FORMATE: log/regie.md lesen, mit tools/pruefbogen.py prüfen. Eigene Motive, keine Marken, nichts kopieren.
- SPOT-IT-TITEL (27.12.): Sind weniger als 60 Titel in den letzten 14 Tagen unbenutzt oder findet die Prüfung Doppel, holt der Lauf selbst neue bei Gemini: Auftrag nach ki/auftraege/020_titel_spotit.json (alle vorhandenen Titel mitgeben), Workflow gemini-team.yml, Ergebnis im Zweig ki-status. Jeden Titel prüfen (ehrlich, keine falschen Zahlen, nicht zu ähnlich), gute hinten an Liste T in tools/spotit.py hängen, in log/changes.md notieren, im nächsten Bericht nennen.
- QUERVERWEISE bleiben aus (data/querverweise.json).
- QUICKADOO: Ein Kanal bekommt sein Spiel auf quickadoo.com erst, wenn mindestens 2 Shorts rund 60 % erreichen und das Format danach etwa eine Woche hält, und nach Ja von Gzim. Erst dann Hinweis in den Shorts.

## 5. Hochladen
- ENDKONTROLLE (01.01.2027): Vor jedem Einreihen ausser Spot It `python3 tools/endkontrolle.py <Liste>`; in probe_rein.py läuft sie von selbst. Nein heisst: nicht einreihen, Video verbessern, höchstens drei Versuche, dann Gzim fragen. Die Grenzen nie lockern, damit ein Video durchkommt. Neue Formate prüft zusätzlich jemand, der sie nicht gebaut hat (log/regie.md 4.6).
- HAUPTWEG für alle Kanäle: Warteschlange in Google Drive, `python3 tools/warteschlange.py rein <Datei>` (weitere Befehle: zeigen, verschieben, titel, weg, fegen). Mindestens 90 Minuten Vorlauf, höchstens 11 Videos pro Aufruf, wiederholen bis «alles in der Warteschlange» kommt. Das Google-Programm lädt jede Stunde (rund :54) hoch.
- Bauen: Spot It mit produce.py (unverändert). Die anderen ab 2 Videos auf den GitHub-Rechnern (Ja von Gzim 02.01.2027, gratis): `python3 tools/cloud.py kanal NUMMER:KANAL:TAG:SLOT ...`, die 3D-Kanäle mit `python3 tools/cloud.py drei formen:5 steine2:3 zahlen:2` (vorher pushen, Anleitung in der Datei). Die Videos liegen danach in media/, bei «kanal» auch die Einträge in /tmp/neu60. Fällt GitHub aus: tools/bauen60.py hier. Danach wie immer Bilder ansehen, dann `POSTIZ_LISTE=/tmp/leer.json python3 tools/probe_rein.py /tmp/neu60/*.json` (leer.json = {"output":{"posts":[]}}). Danach state.json-Zähler (team_<Kanal>) erhöhen, log/changes.md nachführen, pushen. mp4 nie nach main committen.
- RESERVE: Fehlt ein Video 12 Stunden vor dem Termin auf YouTube, mit `python3 tools/lager.py put <Liste>` ins GitHub-Lager legen und yt-upload.yml für den Tag starten. Knapper Termin: tools/google_upload.py (liste → lager/google.json committen und pushen → senden). Alle Wege erkennen gleichen Titel + Termin als «schon da».
- POSTIZ ist beendet, dort nichts mehr planen. Der Server läuft am 11.01.2027 aus. google/Code.gs ändert und stellt nur Gzim bereit oder Claude in seinem Chrome mit seinem Ja.

## 6. Zahlen
- DATENSCHUTZ (Gzim 02.01.2027, YouTube-API-Regeln): In dieses öffentliche Repo kommen nur Zahlen, die jeder auf YouTube sieht, dazu die Studio-Werte in data/studio_werte.csv. Wiedergabe, Zuschauerkurven, Herkunft und Abos pro Short sind privat: ki-team mit add_repo (push) anbinden, `python3 tools/voll.py holen`, dann liegen sie in /tmp/kanal-daten/zahlen_voll/<Tag>.json. Nie hier ablegen, auch nicht in log/. Das gilt auch, wenn eine Aufgabe noch `git show origin/yt-status:zahlen/...` für auswertung.py oder weggewischt.py nennt.
- FREMDE DATEN: Rohdaten fremder Videos und Wortlaut von Kommentaren nie speichern, nur die Erkenntnis (Kommentare: log/kommentare.md, Hooks: Projekt-Doc hook-studie). log/comments_seen.json: Nummern älter als 30 Tage löschen.
- Wird ein Kanal gelöscht, seine Zahlen und Schlüssel innert 30 Tagen entfernen, vorher die Erkenntnisse festhalten.
- `python3 tools/zahlen_db.py`, dann `python3 tools/videodb.py --report`. `python3 tools/auswertung.py /tmp/kanal-daten/zahlen_voll/<Tag>.json` nennt die schwächste Stelle pro Kanal. Immer mit dem eigenen Kanal vergleichen, ab rund 5 Videos pro Gruppe.
- Fast jeder Short bekommt eine Testrunde von rund 1'000 Aufrufen. Wichtig sind die, die darüber kommen. Unter 300 nach 24 Stunden heisst: YouTube spielt kaum aus, das sagt nichts über die Idee.

## 7. Entfällt seit 01.01.2027
Änderungspause, 12-Stunden-Regel und alte Messlatten, Test «HELL», Figuren-Format vom 22.12., Viral Radar, «Schneller produzieren», Sonntags-Tests, Umzugsplan weg von Postiz. Which Is More und Two Paths hat Gzim gelöscht.

## 8. Instagram
Bewirbt nur noch Bolt Isles (28.12.). Andere Läufe planen, ändern und löschen in Nimply nichts. Leere Termine sind kein Fehler.

## 9. Webseiten und Schlüssel
- KNOPFTEST (01.01.2027): Vor jeder neuen Fassung von quickadoo.com oder boltisles.com `tools/knopftest/` in einer lokalen Kopie laufen lassen. Neuer Knopf = neue Zeile im Test.
- GOOGLE-APP (Projekt pickasim-517509, Name «Pick A Sim», seit 02.01.2027 umgestellt): Startseite https://quickadoo.com/studio/, Datenschutz /studio/privacy, Bedingungen /studio/terms, autorisierte Domain nur quickadoo.com. Diese drei Seiten müssen online bleiben (Quelle: Zweig quickadoo-zaehler, studio_bauen.py). Clients: «Kanal-Upload» (Google-Programm) und «Direkt-Upload» (GitHub), nie ändern oder löschen. Status «In Produktion» lassen. Der Client «Postiz» ist gelöscht (bis rund 01.02.2027 wiederherstellbar).
- pickasim.tech wird nicht mehr gebraucht und läuft am 12.12.2027 ohne Verlängerung aus. Nirgends mehr eintragen.
- quickadoo.com ist die Hauptdomain. Dort steht nur «Gzim A.», nie der volle Name.
- Anmeldefehler (invalid_grant): betrifft es nur einen Weg (Google oder GitHub), den anderen nehmen und im Bericht nennen. Betrifft es beide, sofort melden.
