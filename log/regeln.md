# REGELN – einzige gültige Regeldatei (Stand 20.12.2026 abends)

Gilt vor allen älteren Angaben in log/stats.md, vor «jeden Abend»-Texten und vor den Aufgaben-Texten. Neue Entscheide des Nutzers HIER eintragen (mit Datum) und Überholtes hier ersetzen, nicht anhängen. log/stats.md ist das Zahlen-Protokoll, log/changes.md das Änderungs-Protokoll.

## 1. Rhythmus (Nutzer 20.12.2026 abends: Produktion gleichmässig verteilen, jeden Tag prüfen, nur Fehler melden, sonst bleibt es bei Mittwoch und Sonntag)
- EINE Aufgabe, täglich 21:37 Zürich.
- SPRACHE (Nutzer 20.12.2026): Push-Meldungen UND die Zusammenfassung am Ende jedes Laufs im Chat immer auf Deutsch, kurz und einfach. Englisch nur für Instagram-Texte, YouTube-Texte und Antwortvorschläge zu Kommentaren.
- JEDEN TAG, still: prüfen (Abschnitt 1a) und einen Tag produzieren (heute + 8). Keine Meldung, ausser es gibt einen Fehler.
- MITTWOCH und SONNTAG zusätzlich: Zahlen auswerten, Instagram füllen, Kommentare, Bericht an den Nutzer. SONNTAG zusätzlich: Wochenanalyse, Viral Radar, Tests.
- Ohne Claude laufen täglich bei GitHub: «YouTube-Zahlen» (17:20 UTC → Zweig yt-status, zahlen/<Tag>.json) und «YouTube-Tagesupload» (18:10, nachholen 20:10 und 03:10 UTC → uploads/<Tag>.json). GitHub startet oft verspätet.
- VORRAT gleichmässig: alle Kanäle immer bis heute + 8 gefüllt, jeden Abend genau der eine fehlende Tag. Sind mehrere Tage offen: höchstens 2 pro Abend, frühester zuerst, für alle Kanäle gleich weit, bis wieder heute + 8 erreicht ist. Die drei Kanäle mit offenem Entscheid (Abschnitt 4) zählen dabei nicht mit, auch nicht für die Vorrats-Meldung. Nie weiter als 14 Tage (der VPS löscht nach 16 Tagen).

### 1a. Tägliche Prüfung
1. Postiz (postsListTool, gestern bis heute + 8): kein Post mit Fehler, kein vergangener Termin noch in der Warteschlange, nichts doppelt (gleicher Kanal + Termin, auch nicht gleichzeitig direkt hochgeladen).
2. Direkt-Upload: Kanäle über Google (Abschnitt 9 Punkt 9): alle Termine bis heute + 8 in log/google_uploads.json «hochgeladen» oder «schon da». Für sie gibt es KEINE uploads/<Tag>.json, das ist kein Fehler. Nur was über das GitHub-Lager lief: uploads/<morgen>.json vollständig «hochgeladen» oder «schon da». Für beide: die letzten 24 h sind öffentlich (zahlen-Datei oder TubeAlfred youtube_videos_batch).
3. GitHub-Läufe: Zahlen-Datei von heute (nach 21:00 Zürich) oder gestern vorhanden, kein Kanal mit «fehler». Fehlt sie: Workflow yt-stats.yml einmal selbst starten.
4. Verbindungen: integrationList zeigt alle 10 Kanäle; Nimply list_channels tokenStatus HEALTHY und kein FAILED-Post der letzten 24 h.
5. Vorrat: `python3 produce.py --plan <heute+8>` nach der Produktion leer (Ausnahmen Abschnitt 4).
6. Speicher: `gh api repos/gzimademi3-max/channel-media --jq .size` (in KB). Nur mittwochs und sonntags, über 5'000'000 im Bericht nennen.
MELDEN, wenn: ein Video nicht erschienen ist, eine Verbindung getrennt ist, ein Upload-Limit oder eine Sperre gemeldet wird, Postiz nicht erreichbar ist, GitHub-Läufe auch nach einem Neustart fehlschlagen, der Vorrat unter 6 Tage fällt oder die Produktion abbricht. Was sich selbst beheben lässt, zuerst beheben und dann in einem Satz mitmelden, was war. Kein Fehler: KEINE Meldung. Einzelne Shorts mit wenig Aufrufen sind kein Fehler. Derselbe ungelöste Fehler wird nicht jeden Abend neu gemeldet, sondern erst wieder am Mittwoch oder Sonntag (log/fehler.json: {"<kurzer Schlüssel>": "<gemeldet am>"}; behobene löschen).

## 2. Feste Regeln des Nutzers
- ZIEL: möglichst viele Kanäle monetarisieren, die Daten aller Kanäle nutzen, mehr Aufrufe und Abos. Schwellen: log/stats.md «MONETARISIERUNGS-ZIEL». Fehlende Ressourcen beim Nutzer anfragen.
- YouTube-/Instagram-Richtlinien immer einhalten. Nie bezahlen, keine Credits kaufen (Nutzungslimit → warten). Keine Passwörter. Nie kommentieren oder antworten, nur Antworten vorschlagen.
- Veröffentlichte Videos nie löschen. Produzierte Videos verschieben statt löschen. Geplante Posts erst löschen, wenn der Ersatz für denselben Termin steht.
- Titel ohne unbelegte Behauptungen («Only 1%», «Only Smart People» nicht verwenden). Kein Titel innerhalb 14 Tagen doppelt (4 pro Tag braucht rund 56 Titel), kein Thema/Frage-Set innerhalb von 4 Wochen doppelt, benachbarte Shorts nie gleiche Farbwelt.
- Formate/Kanäle pausieren oder ersetzen nur nach Entscheid des Nutzers. Neue Kanäle nur vorschlagen, Anzahl nicht unter 10.
- YouTube Studio wird in diesem Lauf nicht bedient (kein Browser). Zahlen kommen über die offizielle Schnittstelle.

## 3. Mengen
- 4 Shorts pro Tag auf allen Kanälen, Durchläufe: ohne Option, --slot2, --slot3, --slot4. Which Is More, Two Paths, Brain Weather: Slot 3 + 4 nur bis 24.12. (SLOT34_BIS).
- HARTE OBERGRENZEN, nie erhöhen oder umgehen: 4 Videos pro Kanal und Tag, 90 Uploads pro Tag total. Meldet YouTube ein Upload-Limit: Kanal sofort auf 2 pro Tag und melden.
- KEINE langen Videos, bis Abos da sind (Entscheid des Nutzers). «Ähnliches Video» entfällt. Fertige Folgen: log/long_vorrat.json.
- Frühere Regeln «zurück auf 3», «80 % → 4 pro Tag» und die Fable-Empfehlung zur Frequenz sind hinfällig. Weniger als 4 nur bei Upload-Limit oder nach Entscheid des Nutzers.

## 4. Formate
- Spielkanäle (kingdom, bounce, marble, country, trackball, spotit, pixelcut): neuer Stil auf allen Slots, prozedural, produce.py regelt Stil, Farbwelt und A/B automatisch. Alte Generatoren *_v12 nicht mehr verwenden.
- QUALITÄTSSTANDARD für alle Formate und neuen Kanäle (Nutzer 19.12.2026): räumliche, beleuchtete Optik mit Leuchten und Schatten; grosse Schrift (Titelzeile ≥ 100 px), am Handy lesbar, untere 20 % frei; ehrliche Simulation (nur den Startwert aussuchen, nichts nachhelfen); sichtbarer Grund, warum jemand ausscheidet; Spannung bis kurz vor Schluss; eigener Klang; jede Folge anders.
- AUS DER ZUSCHAUERBINDUNG (Nutzer 20.12.2026, auf allen Shorts): kein Vorspiel, Handlung ab dem ersten Bild; harter Schnitt rund 1,3 s nach dem Ergebnis, kein Abspann; Bounce «wächst»: jeder Aufprall füllt gleich viel Fläche, 12–15 % voll nach 4 s; Spot It: Auflösung nach Runde 1 und 2 nur 0,9 s. Neue Varianten müssen das auch einhalten.
- ABWECHSLUNG (Nutzer 20.12.2026): 8 Farbwelten nach Sendereihenfolge (glowkit.merke/farbe), Spot It 41 Paare pro Runde (data/spotit_order.json).
- COUNTRY-SERIEN: Der gezeigte Sieger steht als «winner» in log/scheduled.json. Nie alte Folgen nachrechnen.
- TEST «HELL» (Nutzer 22.12.2026, Ideen aus der Zusammenarbeit mit Antigravity, Dateien *_hell_*, Variante «hell» in log/videos.csv): helle Fassungen gegen die übrigen Shorts desselben Kanals derselben Tage.
  - Marble 2 von 4 (22.–25.12., 8 Videos, erstes Aus früher), Bounce 2 von 4 (22.–25.12., dazu 28.12. und 29.12., 10 Videos), Kingdom und Country je 1 von 4 (22.–28.12., je 7), Track The Ball 1 von 4 ab 30.12. (produce.py AB_TEST, goldener Becher). Alles fertig eingeplant, NICHT ersetzen, NICHT nachproduzieren.
  - AUSWERTUNG: Marble und Bounce im Bericht vom 27.12. (nur Videos ab 24 h; sind es weniger als 7, am 30.12.), Kingdom und Country am 30.12., Track The Ball am 06.01. Vergleich: Median Aufrufe, Start-Quote, Gesehen in %. Übernehmen, wenn Median ≥ 110 % UND Start-Quote nicht schlechter. Median ≤ 90 %: verwerfen. Dazwischen: 7 weitere Videos. Ist das YouTube-Problem mit den 0-Aufrufe-Shorts noch offen oder sind Null-Starts dabei: verlängern statt entscheiden. Bounce «hell» ist 30 s lang und ein anderes Spiel, Gesehen in % darum nur mit Vorsicht vergleichen.
  - Nicht in den Stil-Vergleich vom 27.12. einrechnen. Pixel Cut und Spot It bleiben unverändert (Nutzer 22.12.).
- FIGUREN-FORMAT (Variante «figur»): Which Is More, Two Paths, Brain Weather haben am 22.12. je 1 Probevideo. Der Nutzer versteht es als neues Format dieser drei Kanäle. Beim Entscheid vom 23.12. zuerst diese Richtung vorlegen, erst danach die älteren Ersatzideen. Es gibt noch keinen Generator, jede Folge ist ein eigener Regieplan (Projekt-Doc claude/antigravity-zusammenarbeit.md).
- TESTS ab 28.12.: Spot It «flip» (Bounce «rings» entfällt seit 22.12., siehe «HELL»), 1 von 4 Slots, gegen die übrigen Shorts desselben Kanals derselben Tage, ab 7 Videos (im Bericht vom 06.01.). Übernehmen: Spot It bei Median ≥ 100 % und mindestens 1 Short über 3'000. Nicht in den Stil-Vergleich vom 27.12. einrechnen.
- Pausiert, nie löschen: JarWorld-Format, Money-Fork-Format.
- Which Is More, Two Paths, Brain Weather: geplant bis 27.12., Entscheid am 23.12. 22:30 über eine eigene Erinnerung (Median nach 1 Tag: 800 / 600 und ≥ 3 neue Abos / 500; wer verfehlt, wird ersetzt). Bis und mit 23.12. für diese drei NICHTS produzieren und nichts nachfüllen. Ab 24.12. täglich nach Stand in log/changes.md: (a) Kanal bleibt → Folgen nachfüllen, 4 pro Tag, höchstens 2 Tage pro Abend nachholen; (b) ersetzt und vom Nutzer umgestellt → neues Format, 4 pro Tag; (c) ersetzt, aber noch nicht bestätigt → altes Format mit 2 pro Tag, immer nur die nächsten 3 Tage, damit keine Lücke entsteht. Alte Versionen *_v12 ab 28.12. auch bei Which Is More nicht mehr (produce.py).

## 5. Hochladen
- `python3 payload.py` trennt automatisch. Kanäle mit aktiv_ab in lager/kanaele.json (zurzeit nur trackball) gehen ins Lager, alle anderen nach Postiz (Connector Pickasim MCP, NICHT der alte «Postiz»).
- TRACK THE BALL ab 28.12.: zuerst der Weg über Google, Abschnitt 9 Punkt 9. Das Lager ist dafür nur noch der Ersatz.
- LAGER-KANÄLE (sofort hochladen statt erst am Vorabend, damit Fehler früh auffallen): `python3 tools/lager.py put media/lager_neu.json`, dann für jeden Tag nacheinander `gh api -X POST repos/gzimademi3-max/channel-media/actions/workflows/yt-upload.yml/dispatches -f ref=main -f 'inputs[tag]=<Tag>'`, jeweils warten bis fertig, in yt-status uploads/<Tag>.json prüfen («hochgeladen» oder «schon da»). YouTube veröffentlicht zum Termin selbst. Diese Videos nie zusätzlich in Postiz planen. Schlägt ein Upload zweimal fehl: melden, der Zeitplan versucht es am Vorabend nochmals.
- Lager-Tage in der Vergangenheit, die laut yt-status hochgeladen sind, mit `python3 tools/lager.py weg <Tag>` leeren.
- POSTIZ: mp4 NIE nach main committen. `tools/push_media.sh <dateien>` druckt einen SHA → uploadFromUrlTool mit https://raw.githubusercontent.com/gzimademi3-max/channel-media/<SHA>/media/<datei> → Pfade in media/uploaded.json ({"media/x.mp4": "<postiz-pfad>"}) → payload.py → integrationSchedulePostTool. Erst wenn eine Portion ganz hochgeladen ist, die nächste pushen.
- Danach `python3 payload.py --done`, committen, pushen.
- Umzug weg von Postiz: Abschnitt 9.

## 6. Zahlen
- `python3 tools/zahlen_db.py` trägt alle Tageszahlen seit dem letzten Lauf in log/videos.csv ein, dann `python3 tools/videodb.py --report`. Fehlende Tage meldet es. Nicht mehr einzeln über postAnalyticsTool holen.
- `python3 tools/auswertung.py <zahlen-Datei>` nennt pro Kanal die schwächste Stelle: Start (Ziel ≥ 45 % schauen weiter), Halten (von Sekunde 4 sind bei Sekunde 9 noch ≥ 75 % da), Gesehen (≥ 70 %), Abos (≥ 1 pro 1'000 Aufrufe). Mittwochs und sonntags, nicht täglich. Der Knick bei Sekunde 4 kommt überall vor und ist normal. Immer relativ zum Median des eigenen Kanals, mindestens ~5 Videos pro Gruppe.
- AUSGANGSWERTE alter Stil, Abos pro 1'000 Aufrufe: Kingdom 1.33, Brain Weather 0.76, Country 0.57, Marble 0.54, Bounce 0.52, Pixel Cut 0.50, Which Is More 0.20, Two Paths 0.11. Zusätzlich den Anteil der Shorts ≥ 1'500 Aufrufe nennen: Fast jeder Short bekommt rund 1'000 oder nichts, wichtig sind die, die darüber kommen.
- Melden: 27.12. neuer Stil (ab 19.12. 14:30 UTC) gegen 12.–18.12., unter 80 % Rückkehr vorschlagen; 27.12. und 03.01. Aufrufe pro Short UND pro Tag. Null-Starts (< 10 Aufrufe) getrennt nach den 7 Spielkanälen und den 3 übrigen.

## 7. Verbesserungen
- Nur sonntags: höchstens EINE Änderung pro Kanal, an der schwächsten Stelle, als Test auf 1 von 4 Slots. Ab 7 Videos pro Seite entscheiden: besser → alle Slots, sonst verwerfen. Läuft auf einem Kanal schon ein Test, keinen zweiten starten. Für den neuen Stil gibt es Werte ab 22.12.
- AUSNAHME: Ist etwas über viele Videos und Kanäle eindeutig (wie die Schnitt-Regeln vom 20.12.), dem Nutzer vorschlagen, es ohne Test überall umzusetzen. Klar besser laufende Elemente zuerst auf 2 ähnlichen Kanälen testen.
- Viral Radar nur sonntags nach log/viral_radar.md, höchstens 3 Kanäle pro Woche, zählt als die eine Änderung des Kanals: Thema und Spielprinzip des Kanals bleiben, nie kopieren.
- Klar fehlerhafte Titel oder Videos dürfen jederzeit ersetzt werden.
- SCHNELLER PRODUZIEREN, schrittweise (Nutzer 20.12.2026: «mit der Zeit umsetzen, über Tage und Wochen»). Nur sonntags, höchstens EIN Schritt pro Sonntag, der Reihe nach. Ein Schritt gilt erst, wenn alle Videos eines Probetages neu gegen alt BITGLEICH sind (gleiche Datei; bei Bounce glow2 gleiche Titel und Ablauf) und Titel, Termine, state.json und Manifest gleich herauskommen. Sonst verwerfen, nichts davon in die Produktion. Zeiten vorher/nachher in log/changes.md und einen Satz im Sonntagsbericht.
  1. (27.12.) Bounce glow2 «multi» ist nicht ganz wiederholbar (einige Bilder kurz vor Schluss): Ursache finden und beheben, damit tools/nochmal.py auch dort das gleiche Video liefert. Ändert sich dadurch das Aussehen sichtbar: nicht übernehmen, dem Nutzer melden.
  2. (03.01.) Zwei Kanäle gleichzeitig herstellen (2 Rechenkerne; Schätzung rund 25 % schneller): produce.py so umbauen, dass jeder Kanal in einem eigenen Prozess mit eigenem Zwischen-Manifest läuft und am Ende in der bisherigen Reihenfolge zusammengeführt wird (Titel-Doppelprüfung, state.json, Manifest wie bisher). Erst nach einem bitgleichen Probetag im täglichen Lauf benutzen.
  3. (10.01.) Marble-Suche (rund 20 s pro Short) und Bounce-Zeichnen (Ringe, Linien) beschleunigen.
  4. Danach: neu messen (Zeit pro Kanal) und den nächsten grössten Brocken nehmen, bis ein Tag unter 6 Minuten Rechenzeit liegt.

## 8. Instagram «Pick A Sim» (Nimply, Kanal 812168d3-8f6f-417e-b0d6-90784ccbf7f8)
- 2 Reels pro Tag, 19:00 und 20:00 Zürich. Höchstens 10 gleichzeitig geplant (Gratisplan). Mittwoch füllt Donnerstag bis Sonntag (8), Sonntag füllt Montag bis Mittwoch (6).
- TEST NEUER STIL, Reels vom 23.12.2026 bis 05.01.2027 (Nutzer 20.12.: «ok setze das so um»). Grund: alle Reels vom 15.–20.12. waren alter Stil und kamen auf nur 126–186 Aufrufe, 0 Follower.
  - Nur Shorts im neuen Stil: in log/videos.csv Spalte variant = relief, glow, glow2, rings oder flip. Nie alt_*, nie neu.
  - 19:00: abwechselnd Kingdom und Marble. 20:00: abwechselnd Spot It Fast und Bounce. Keine anderen Kanäle, vor allem nicht Two Paths, Brain Weather, Which Is More.
  - Die schon geplanten Reels vom 21. und 22.12. bleiben stehen und zählen nicht zum Test.
  - AUSWERTUNG im Bericht vom Mittwoch 06.01.2027: Median der Aufrufe aller Test-Reels mit mindestens 1 Tag Laufzeit (Nimply get_analytics scope=post), dazu Follower (Stand 20.12.: 0, vom Nutzer bestätigt). Median ≥ 300 ODER neue Follower: so weitermachen. Sonst ab dann 1 Reel pro Tag um 19:00. Zahlen pro Kanal nennen. Bis zur Auswertung am 06.01. mit denselben Test-Regeln weiter füllen.
- Aus den erlaubten Kanälen immer die besten schon veröffentlichten Shorts der letzten 14 Tage (log/videos.csv), kein Video doppelt, nie zweimal hintereinander derselbe Kanal. Datei (ab 20.12., ohne VPS und GitHub, getestet): `python3 tools/nochmal.py media/<datei aus log/scheduled.json>.mp4 <ziel>.mp4` stellt dasselbe Video nochmals her (bitgleich geprüft; Titel-Zeile vergleichen, 2–3 Einzelbilder ansehen) → Nimply create_media_upload (Dateigrösse genau) → `curl -X PUT -H "Content-Type: video/mp4" --data-binary @<ziel>.mp4 "<uploadUrl>"` muss 200 liefern → complete_media_upload (1080×1920), Typ VIDEO → mediaId im Reel. Ersatz, wenn die Adresse *.r2.cloudflarestorage.com gesperrt ist: bis 10.01. «path» an upload_media, sonst push_media.sh + jsDelivr, und dem Nutzer die neue Adresse zum Freischalten nennen. In log/scheduled.json mit channel «instagram» und Quelle-Datei notieren.
- Link-Seite https://nimply.link/pickasims (pageId 2c0474b6-d90b-42bd-aa1c-6443fa3fbadd) bei umbenannten Kanälen anpassen und veröffentlichen.

## 9. Umzug weg von Postiz (Nutzer 20.12.2026: «den Umzug kannst du planen, wenn du genügend Infos hast, dass es stabil läuft»)
Frist: Der VPS läuft am 11.01.2027 aus. Die automatische Verlängerung ist seit 20.12. AUS (vom Nutzer bestätigt), der VPS geht also sicher aus. Letzter erlaubter Postiz-Termin: 10.01.2027. Danach darf nichts mehr in Postiz geplant sein. Der tägliche Lauf prüft die Bedingungen ab 24.12. und entscheidet selbst, wann es losgeht. Kein festes Datum vorher.

STABIL heisst (alles muss zutreffen):
- Track The Ball 22., 23. und 24.12.: alle 12 Shorts sind zum geplanten Termin (höchstens 15 Minuten Abweichung) von selbst öffentlich geworden, keiner doppelt, keiner mit Einschränkung oder Upload-Fehler.
- Ihre Aufrufe liegen im üblichen Rahmen: nicht auffällig mehr Null-Starts als bei den anderen Spielkanälen in denselben Tagen.
- Die Zahlen-Datei kam an 3 Tagen hintereinander automatisch, ohne Neustart von Hand, für alle 10 Kanäle ohne «fehler».
Nicht erfüllt: nicht umstellen, Ursache beheben, ab da neu zählen.

ABLAUF, sobald stabil (es braucht kein Löschen und keine Doppel):
1. Stufe 1: bei 3 Kanälen (Spot It, Pixel Cut, Bounce) in lager/kanaele.json aktiv_ab auf den ersten Tag setzen, für den in Postiz noch NICHTS geplant ist (normal heute + 8). Schon geplante Postiz-Posts laufen einfach aus. Danach produzieren wie üblich und prüfen, dass alle Videos «hochgeladen» sind (privat mit Termin).
2. Stufe 2: nach 3 Abenden ohne Upload-Fehler die übrigen Kanäle gleich umstellen.
3. Spätestens am 02.01. muss alles umgestellt sein (dann ist der letzte Postiz-Termin der 10.01.). Ist es bis 30.12. nicht stabil: dem Nutzer als Fehler melden und vorschlagen, den VPS zu verlängern (bezahlen tut nur der Nutzer).
4. Geht auf einem Kanal etwas schief: zuerst der Ersatzweg über das GitHub-Lager. Geht auch der nicht: aktiv_ab dort zurück auf null, die betroffenen Tage über Postiz planen (nur bis 10.01.2027), melden.
5. Instagram: braucht VPS und GitHub nicht mehr, Weg in Abschnitt 8 (am 20.12. getestet bis «Typ VIDEO»; das erste Reel damit nach der Veröffentlichung prüfen).
6. Wenn der letzte Postiz-Post veröffentlicht ist: prüfen, dass Postiz leer ist, und es dem Nutzer melden. Die Webseite ist schon bei GitHub. Nichts selbst kündigen.
7. WEBSEITE pickasim.tech: In der Google-App als Startseite, Datenschutz und AGB eingetragen, muss erreichbar bleiben. Umzug zu GitHub Pages am 20.12. gemacht: Seite veröffentlicht (Quelle website/, Workflow «Webseite», nur von Hand starten), Domain bei GitHub eingetragen, DNS bei Hostinger umgestellt (4 A-Einträge @, www → gzimademi3-max.github.io; postiz zeigt weiter auf den VPS und bleibt bis zum Schluss). ERLEDIGT 21.12.2026 (Screenshot Nutzer): DNS check successful, «Enforce HTTPS» aktiv. Keine tägliche Prüfung mehr nötig. Nach dem Abschalten von Postiz den Satz über den eigenen Server in website/privacy.html entfernen und den DNS-Eintrag postiz vom Nutzer löschen lassen.
7a. DOMAIN pickasim.tech wird bei Hostinger NICHT verlängert (Nutzer 20.12.). Automatische Verlängerung ist aus (vom Nutzer am 20.12. bestätigt). Ablauf: 12.12.2027 (Screenshot 20.12.2026). Eine einmalige Erinnerung ist für den 08.11.2027 angelegt. Mindestens 4 Wochen vor dem Ablauf: Custom domain bei GitHub Pages entfernen (Seite läuft dann unter https://gzimademi3-max.github.io/channel-media/), die drei Adressen und die autorisierte Domain in der Google-App durch den Nutzer umstellen lassen und prüfen, dass Uploads weiter gehen. Keine neuen Dinge auf diese Domain bauen. Im Bericht rechtzeitig erinnern.
8. SCHLÜSSEL: Die Google-App (Projekt pickasim-517509, laut Nutzer sein einziges) steht laut Screenshot vom 20.12. auf «In Produktion». Die 7-Tage-Frist des Testmodus gilt damit nicht. Meldet die Zahlen-Datei oder ein Upload trotzdem einen Anmeldefehler (invalid_grant): betrifft es nur einen Weg (Google oder GitHub), den anderen nehmen und im nächsten Bericht nennen; betrifft es beide, sofort melden, bis 10.01.2027 über Postiz planen und den Umzug stoppen.
9. NEUER WEG ÜBER GOOGLE (Nutzer 20.12.: «ja»; Test 20.12. 20:25 erfolgreich: J45i4ixqGzw, Track The Ball 28.12. 17:30 UTC): eigenes Apps Script des Nutzers (google/Code.gs; Änderungen daran muss der Nutzer selbst einfügen und neu bereitstellen), damit keine Videos mehr auf GitHub liegen. Gründe: Archiv 2,8 GB nach 12 Tagen (GitHub rät dringend zu unter 5 GB), Actions sind für Software-Projekte gedacht. Zurzeit NUR Track The Ball, ab 28.12.:
   a) `python3 tools/google_upload.py stand` muss trackball unter «verbunden» zeigen. b) payload.py schreibt media/lager_neu.json. c) `python3 tools/google_upload.py liste media/lager_neu.json`, lager/google.json mit `git add lager/google.json` committen und nach main pushen. d) `python3 tools/google_upload.py senden media/lager_neu.json` (wartet bis 7 Min. auf GitHub, rund 20 s pro Video), alle müssen «hochgeladen» oder «schon da» sein. Erst danach payload.py --done.
   Geht a) oder d) nicht: `python3 tools/lager.py put media/lager_neu.json` und Ablauf nach Abschnitt 5 (GitHub). Doppelte verhindern beide Wege selbst (gleicher Titel + Termin). Grund in log/changes.md notieren und im nächsten Bericht nennen; bei Netzsperre fehlen die Domains script.google.com / script.googleusercontent.com in den Claude-Einstellungen.
   Stabil ist der Weg nach 3 Läufen hintereinander ohne Rückfall auf GitHub. Alle 10 Kanäle sind seit 20.12. 20:46 verbunden, Anmeldung bei allen geprüft («bereit»); der Nutzer muss nichts mehr tun. Nach den 3 Läufen laufen die Stufen 1 und 2 oben über Google statt über das Lager, GitHub bleibt Ersatz (Nutzer 20.12.). Die Frist 02.01. bleibt. Ist er bis 27.12. nicht stabil: Stufen wie oben über GitHub machen.
Jede Stufe im nächsten Bericht (Mittwoch/Sonntag) in einem Satz melden und in log/changes.md notieren.
