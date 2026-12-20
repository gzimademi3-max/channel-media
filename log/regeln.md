# REGELN – einzige gültige Regeldatei (Stand 20.12.2026 abends)

Gilt vor allen älteren Angaben in log/stats.md, vor «jeden Abend»-Texten und vor den Aufgaben-Texten. Neue Entscheide des Nutzers HIER eintragen (mit Datum) und Überholtes hier ersetzen, nicht anhängen. log/stats.md ist das Zahlen-Protokoll, log/changes.md das Änderungs-Protokoll.

## 1. Rhythmus (Nutzer 20.12.2026 abends: Produktion gleichmässig verteilen, jeden Tag prüfen, nur Fehler melden, sonst bleibt es bei Mittwoch und Sonntag)
- EINE Aufgabe, täglich 21:37 Zürich.
- JEDEN TAG, still: prüfen (Abschnitt 1a) und einen Tag produzieren (heute + 8). Keine Meldung, ausser es gibt einen Fehler.
- MITTWOCH und SONNTAG zusätzlich: Zahlen auswerten, Instagram füllen, Kommentare, Bericht an den Nutzer. SONNTAG zusätzlich: Wochenanalyse, Viral Radar, Tests.
- Ohne Claude laufen täglich bei GitHub: «YouTube-Zahlen» (17:20 UTC → Zweig yt-status, zahlen/<Tag>.json) und «YouTube-Tagesupload» (18:10, nachholen 20:10 und 03:10 UTC → uploads/<Tag>.json). GitHub startet oft verspätet.
- VORRAT gleichmässig: alle Kanäle immer bis heute + 8 gefüllt, jeden Abend genau der eine fehlende Tag. Sind mehrere Tage offen: höchstens 2 pro Abend, frühester zuerst, für alle Kanäle gleich weit, bis wieder heute + 8 erreicht ist. Nie weiter als 14 Tage (der VPS löscht nach 16 Tagen).

### 1a. Tägliche Prüfung
1. Postiz (postsListTool, gestern bis heute + 8): kein Post mit Fehler, kein vergangener Termin noch in der Warteschlange, nichts doppelt (gleicher Kanal + Termin, auch nicht gleichzeitig direkt hochgeladen).
2. Direkt-Upload: uploads/<morgen>.json vollständig «hochgeladen» oder «schon da»; die letzten 24 h sind öffentlich (zahlen-Datei oder TubeAlfred youtube_videos_batch).
3. GitHub-Läufe: Zahlen-Datei von heute (nach 21:00 Zürich) oder gestern vorhanden, kein Kanal mit «fehler». Fehlt sie: Workflow yt-stats.yml einmal selbst starten.
4. Verbindungen: integrationList zeigt alle 10 Kanäle; Nimply list_channels tokenStatus HEALTHY und kein FAILED-Post der letzten 24 h.
5. Vorrat: `python3 produce.py --plan <heute+8>` nach der Produktion leer (Ausnahmen Abschnitt 4).
MELDEN, wenn: ein Video nicht erschienen ist, eine Verbindung getrennt ist, ein Upload-Limit oder eine Sperre gemeldet wird, Postiz nicht erreichbar ist, GitHub-Läufe auch nach einem Neustart fehlschlagen, der Vorrat unter 6 Tage fällt oder die Produktion abbricht. Was sich selbst beheben lässt, zuerst beheben und dann in einem Satz mitmelden, was war. Kein Fehler: KEINE Meldung. Einzelne Shorts mit wenig Aufrufen sind kein Fehler. Derselbe ungelöste Fehler wird nicht jeden Abend neu gemeldet, sondern erst wieder am Mittwoch oder Sonntag (log/fehler.json: {"<kurzer Schlüssel>": "<gemeldet am>"}; behobene löschen).

## 2. Feste Regeln des Nutzers
- YouTube-/Instagram-Richtlinien immer einhalten. Nie bezahlen, keine Credits kaufen (Nutzungslimit → warten). Keine Passwörter. Nie kommentieren oder antworten, nur Antworten vorschlagen.
- Veröffentlichte Videos nie löschen. Produzierte Videos verschieben statt löschen. Geplante Posts erst löschen, wenn der Ersatz für denselben Termin steht.
- Titel ohne unbelegte Behauptungen («Only 1%», «Only Smart People» nicht verwenden). Kein Titel innerhalb 14 Tagen doppelt (4 pro Tag braucht rund 56 Titel), kein Thema/Frage-Set innerhalb von 4 Wochen doppelt, benachbarte Shorts nie gleiche Farbwelt.
- Formate/Kanäle pausieren oder ersetzen nur nach Entscheid des Nutzers. Neue Kanäle nur vorschlagen, Anzahl nicht unter 10.
- YouTube Studio wird in diesem Lauf nicht bedient (kein Browser). Zahlen kommen über die offizielle Schnittstelle.

## 3. Mengen
- 4 Shorts pro Tag auf allen Kanälen, Durchläufe: ohne Option, --slot2, --slot3, --slot4. Which Is More, Two Paths, Brain Weather: Slot 3 + 4 nur bis 24.12. (SLOT34_BIS).
- HARTE OBERGRENZEN, nie erhöhen oder umgehen: 4 Videos pro Kanal und Tag, 90 Uploads pro Tag total. Meldet YouTube ein Upload-Limit: Kanal sofort auf 2 pro Tag und melden.
- KEINE langen Videos, bis Abos da sind. «Ähnliches Video» entfällt.

## 4. Formate
- Spielkanäle (kingdom, bounce, marble, country, trackball, spotit, pixelcut): neuer Stil auf allen Slots, prozedural, produce.py regelt Stil, Farbwelt und A/B automatisch. Alte Generatoren *_v12 nicht mehr verwenden. Qualitätsstandard: log/stats.md «NEUER QUALITÄTSSTANDARD» und Projekt-Dokument claude/qualitaetsstandard.md.
- A/B ab 28.12.: Bounce «rings», Spot It «flip», je 1 von 4 Slots, Auswertung ab ~7 Videos (Sonntag 03.01. oder Mittwoch 06.01.).
- Which Is More, Two Paths, Brain Weather: Entscheid am 23.12. 22:30 über eine eigene Erinnerung (Messlatte Median nach 1 Tag: 800 / 600 und ≥ 3 neue Abos / 500). Bis dahin für Tage ab 28.12. NICHTS für diese drei produzieren und keine Folgen nachfüllen. Am 27.12. nachholen: neues Format, falls der Nutzer den Kanal umgestellt hat, sonst altes Format mit 2 pro Tag.

## 5. Hochladen
- `python3 payload.py` trennt automatisch. Kanäle mit aktiv_ab in lager/kanaele.json (zurzeit nur trackball) gehen ins Lager, alle anderen nach Postiz (Connector Pickasim MCP, NICHT der alte «Postiz»).
- LAGER-KANÄLE (sofort hochladen statt erst am Vorabend, damit Fehler früh auffallen): `python3 tools/lager.py put media/lager_neu.json`, dann für jeden Tag nacheinander `gh api -X POST repos/gzimademi3-max/channel-media/actions/workflows/yt-upload.yml/dispatches -f ref=main -f 'inputs[tag]=<Tag>'`, jeweils warten bis fertig, in yt-status uploads/<Tag>.json prüfen («hochgeladen» oder «schon da»). YouTube veröffentlicht zum Termin selbst. Diese Videos nie zusätzlich in Postiz planen. Schlägt ein Upload zweimal fehl: melden, der Zeitplan versucht es am Vorabend nochmals.
- Lager-Tage in der Vergangenheit, die laut yt-status hochgeladen sind, mit `python3 tools/lager.py weg <Tag>` leeren.
- POSTIZ: mp4 NIE nach main committen. `tools/push_media.sh <dateien>` druckt einen SHA → uploadFromUrlTool mit https://raw.githubusercontent.com/gzimademi3-max/channel-media/<SHA>/media/<datei> → Pfade in media/uploaded.json ({"media/x.mp4": "<postiz-pfad>"}) → payload.py → integrationSchedulePostTool. Erst wenn eine Portion ganz hochgeladen ist, die nächste pushen.
- Danach `python3 payload.py --done`, committen, pushen.
- Umzug weg von Postiz: Abschnitt 9.

## 6. Zahlen
- `python3 tools/zahlen_db.py` trägt alle Tageszahlen seit dem letzten Lauf in log/videos.csv ein, dann `python3 tools/videodb.py --report`. Fehlende Tage meldet es. Nicht mehr einzeln über postAnalyticsTool holen.
- `python3 tools/auswertung.py <zahlen-Datei>` nennt pro Kanal die schwächste Stelle (Start / Halten / Gesehen / Abos). Immer relativ zum Median des eigenen Kanals, mindestens ~5 Videos pro Gruppe.
- Melden: 27.12. neuer Stil (ab 19.12. 14:30 UTC) gegen 12.–18.12., unter 80 % Rückkehr vorschlagen; 27.12. und 03.01. Aufrufe pro Short UND pro Tag. Null-Starts (< 10 Aufrufe) getrennt nach den 7 Spielkanälen und den 3 übrigen.

## 7. Verbesserungen
- Nur sonntags: höchstens EINE Änderung pro Kanal, an der schwächsten Stelle, als Test auf 1 von 4 Slots. Ab 7 Videos pro Seite entscheiden: besser → alle Slots, sonst verwerfen. Läuft auf einem Kanal schon ein Test, keinen zweiten starten. Für den neuen Stil gibt es Werte ab 22.12.
- Viral Radar nur sonntags nach log/viral_radar.md: Thema und Spielprinzip des Kanals bleiben, nie kopieren.
- Klar fehlerhafte Titel oder Videos dürfen jederzeit ersetzt werden.

## 8. Instagram «Pick A Sim» (Nimply, Kanal 812168d3-8f6f-417e-b0d6-90784ccbf7f8)
- 2 Reels pro Tag, 19:00 und 20:00 Zürich. Höchstens 10 gleichzeitig geplant (Gratisplan). Mittwoch füllt Donnerstag bis Sonntag (8), Sonntag füllt Montag bis Mittwoch (6).
- Nur die besten schon veröffentlichten Shorts der letzten 14 Tage (log/videos.csv), kein Video doppelt, nie zweimal hintereinander derselbe Kanal. Datei: «path» aus log/scheduled.json an upload_media; kommt Typ DOCUMENT zurück, Video neu rendern, push_media.sh und jsDelivr-Adresse verwenden. In log/scheduled.json mit channel «instagram» und Quelle-Datei notieren.
- Link-Seite https://nimply.link/pickasims (pageId 2c0474b6-d90b-42bd-aa1c-6443fa3fbadd) bei umbenannten Kanälen anpassen und veröffentlichen.

## 9. Umzug weg von Postiz (Nutzer 20.12.2026: «den Umzug kannst du planen, wenn du genügend Infos hast, dass es stabil läuft»)
Frist: Der VPS läuft am 11.01.2027 aus. Danach darf nichts mehr in Postiz geplant sein. Der tägliche Lauf prüft die Bedingungen ab 24.12. und entscheidet selbst, wann es losgeht. Kein festes Datum vorher.

STABIL heisst (alles muss zutreffen):
- Track The Ball 22., 23. und 24.12.: alle 12 Shorts sind zum geplanten Termin (höchstens 15 Minuten Abweichung) von selbst öffentlich geworden, keiner doppelt, keiner mit Einschränkung oder Upload-Fehler.
- Ihre Aufrufe liegen im üblichen Rahmen: nicht auffällig mehr Null-Starts als bei den anderen Spielkanälen in denselben Tagen.
- Die Zahlen-Datei kam an 3 Tagen hintereinander automatisch, ohne Neustart von Hand, für alle 10 Kanäle ohne «fehler».
Nicht erfüllt: nicht umstellen, Ursache beheben, ab da neu zählen.

ABLAUF, sobald stabil (es braucht kein Löschen und keine Doppel):
1. Stufe 1: bei 3 Kanälen (Spot It, Pixel Cut, Bounce) in lager/kanaele.json aktiv_ab auf den ersten Tag setzen, für den in Postiz noch NICHTS geplant ist (normal heute + 8). Schon geplante Postiz-Posts laufen einfach aus. Danach produzieren wie üblich und prüfen, dass alle Videos «hochgeladen» sind (privat mit Termin).
2. Stufe 2: nach 3 Abenden ohne Upload-Fehler die übrigen Kanäle gleich umstellen.
3. Spätestens am 02.01. muss alles umgestellt sein (dann ist der letzte Postiz-Termin der 10.01.). Ist es bis 30.12. nicht stabil: dem Nutzer als Fehler melden und vorschlagen, den VPS zu verlängern (bezahlen tut nur der Nutzer).
4. Geht auf einem Kanal etwas schief: aktiv_ab dort zurück auf null, die betroffenen Tage über Postiz planen, melden.
5. Instagram: Dateien kommen für umgestellte Kanäle nicht mehr vom VPS. Video neu rendern (gleicher Generator + Nummer aus dem Log), tools/push_media.sh, jsDelivr-Adresse an Nimply upload_media. Vor Stufe 2 an einem Reel testen.
6. Wenn der letzte Postiz-Post veröffentlicht ist: prüfen, dass Postiz leer ist, und dem Nutzer melden, dass er den VPS auslaufen lassen kann. Nichts selbst kündigen.
Jede Stufe im nächsten Bericht (Mittwoch/Sonntag) in einem Satz melden und in log/changes.md notieren.
