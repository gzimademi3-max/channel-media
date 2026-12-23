# Änderungs-Log

## 08.12.2026
- tools/jarworld.py: 4 neue Biome (swamp, cave, savanna, bamboo) → 10 Biome statt 6. Grund: bei 2 Shorts/Tag wiederholte sich dasselbe Biom nach 2–3 Tagen (Pond 08./10.12., Desert 09./11.12.) – Regel "jedes Video eigenständig". Getestet: Simulation + Frame-Render ok.
- 2026-12-10: Hooks aller 9 Generatoren beschleunigt; 70 geplante Shorts re-rendered + ersetzt (commits f0c7571, 9ff99b6)
- 2026-12-10: Alle 9 Kanäle auf 2 Shorts/Tag ab 11.12. (Nutzer); 29 Slot-2-Shorts für 11.–15.12. geplant; Wochenproduktion-Aufgaben auf 9 Kanäle + Frequenz-Entscheid aktualisiert
- 2026-12-10: Nischenanalyse umgesetzt (Steckbriefe im Projekt claude/nischen/):
  - bounce: Titel Frage + Zahl, "RINGS LEFT"-Zähler, 12–20 Ringe, 24 s, Ausbruch erst ~2–3 s vor Schluss (Zeitsteuerung), jede 5. Folge "so close", Frage bleibt sichtbar.
  - kingdom: 24 s, Karte läuft ab Frame 1, Regel "Biggest kingdom at year 1000 wins", Welt-Auswahl mit spätem Führungswechsel/knappem Finish, "NEW LEADER"-Banner, Eroberungs-Töne pro Farbe, neue Titel mit Siegregel.
  - marble: Elimination von Letzten an Checkpoints ("LAST PLACE OUT"), Comeback-Auswahl, ungerade Folgen 50 s (A/B-Test), neue Titel.
  - country: Serien "Europe Battle Royale – Part X" (gerade) / "World Flag Cup – Part X" (ungerade), Flaggen-Emojis im Titel, Cliffhanger "Part X+1 tomorrow", 22.5 s.
  - jarworld: Hook zeigt zuerst Tag 100 + Rücksprung, "{Pflanzenfresser} vs {Räuber}: who survives?", Populationszähler, 22.5 s, rotierende Titel.
  - whichismore: 4 Runden, ~20 s, schnellerer Countdown, "Can you get 4/4?", Schluss "_ / 4", Higher-or-Lower-Titel.
  - twopaths: 14 s, Chart ab Frame 1, "Guess the gap after X years", rotierende Titel.
  - brainweather: interaktiver "1% Test" 24 s (5 Aussagen mit Timer, +1 Punkt, Ergebnis-Skala, Loop), neue Titel.
  - pixelcut: "GUESS THE PICTURE!" + Kategorie-Hinweis, "Guess now!" bei Cut 6–8, Zähler "CUT k → n PIECES", kein "16,384" mehr (Abgrenzung ChopChef), Motiv-Reihenfolge rotiert Kategorien, 17 s.
- 2026-12-10: Alle 90 geplanten YouTube-Shorts 11.–15.12. mit den neuen Generatoren neu gerendert, mit neuen Titeln neu geplant, alte Postiz-Posts gelöscht. Pick A Country nummeriert Serienteile jetzt nach Datum (Mittag = World Flag Cup, Abend = Europe Battle Royale, Part = Tag seit 11.12.). produce.py vermeidet doppelte Titel der letzten 14 Tage (tshift).
- 2026-12-11: payload.py --done speichert jetzt den uploads.postiz.com-Pfad je Short in log/scheduled.json ("path"), damit Instagram-Reels eindeutig aus YT-Shorts gewählt werden können (postsListTool liefert keine Anhänge).
- 2026-12-11: JarWorld v3 (Pick-a-species, 3 Artkarten mit Live-Zahlen, Aussterbe-Stempel "X … EXTINCT", Szenarien pred_dies/herb_wiped/plants_crash/balance, 17.6 s statt 22.5 s, Action ab Frame 0) und Which Is More v3 (3 Runden à 3.8 s, Zeitbalken statt Countdown, Tick/Ding-Sounds, "Can you get 3/3?" ab Frame 0, 13.2 s statt ~20 s). Alle 16 geplanten Shorts beider Kanäle (12.–15.12.) neu gerendert, neu geplant (neue Titel/Beschreibungen), alte Posts gelöscht. rr2.py = Re-Render mit neuen Metadaten.
- 2026-12-13 (Sonntagslauf, Fable-Empfehlungen; je 1 Frame geprüft):
  - bounce: neuer Modus "split" (jeder Aufprall = neuer Ball, Ziel 50/64/80/100, Zähler "BALLS: n"), Modus-Zyklus escape/split/grow/escape, DUR 24→20 s, "so close" jede 4. Escape-Folge, Titel "Escape Or Stuck?" ersetzt.
  - kingdom: DUR 24→20 s (Pick-Phase bleibt 2 s), Schluss "Did your color win? Comment it!" + "NEXT ISLAND TOMORROW", nur noch Farb-/Wahl-Titel.
  - marble: 5–6 Murmeln, erste Elimination bei ~20 % (~4 s), Banner "YOUR PICK STILL IN?" nach jeder Elimination. A/B 50 s bleibt bis Studio-Vergleich.
  - country: DUR 22.5→18.5 s, ab 16.12. 8–10 Flaggen, echtes Turnier: Sieger des Vortags (gleiche Serie) kehrt als "CHAMP" (Goldring) zurück, "X DEFENDS THE TITLE!", Titel "Can X Defend The Title?" (Kette startet 16.12., Champion ab 17.12.).
  - pixelcut: +6 eigene Motive (Saturn, Donut, Pinguin, Leuchtturm, Glace, Heissluftballon) → 16 Motive, neue Reihenfolge; vage Titel gestrichen.
  - jarworld: +2 Biome (Mountain Stream, Flower Meadow) → 12; "I Sealed…"-Titel.
  - whichismore: Outro 1.8→1.0 s, Balkenfarben rotieren (3 Paletten), Titel ohne "Only Smart People"; +14 Sets (Quellen geprüft per WebFetch, im src-Feld).
  - twopaths: Variante "mystery" (ungerade Folgen: "$ ???" bis zum Outro + "GUESS THE GAP: $___"), Titel ohne 💸; +16 Szenarien (grosse Alltagsentscheide).
  - brainweather: Format "7-Day Challenge" (16 s, eigenes Label/Ergebnis "ARE YOU IN?", keine 1%-Behauptungen), "Only 1% Of Men"-Titel gestrichen; +13 Challenge-Folgen vor die alten 1%-Folgen gestellt.
  - produce.py: SLOT3 {"bounce": "08:40"} + Option --slot3. payload.py --done löscht keine Unterordner mehr (media/podcast).


- 2026-12-13 (Nutzer): Pick A Country – Albanien in den Flaggen-Pool (Zuschauerwunsch, Twemoji CC-BY 4.0, Typ 'img'), Option ep['guest'] für Sonderfolgen ('YOU ASKED'-Ring, Schluss 'Want your country next? Comment it!'). Sonder-Short 'You Asked For Albania' 13.12. 17:15 UTC (Postiz cmxluubj00063lm7p4c7puufj). Kein Formatumbau.

- 2026-12-13 (Nutzer, nach Studio-Zahlen: «Only 1% Can Pass» 561 Aufrufe in 2.5 h, «Can You Do This For 7 Days?» 1'064 + 5 Kommentare): Brain Weather Mittag (12:20 UTC) = **1%-Test**, Abend (18:00 UTC) = **7-Day Challenge**.
  - Mittag 16.–21.12.: 6 neue 1%-Tests (Backlog-Idx 27–32) eingeplant; die 6 dort geplanten Challenges NICHT gelöscht, sondern auf Abend 22.–27.12. verschoben (gleiche Postiz-Medien).
  - produce.py: Brain Weather slot2 nutzt data/brainweather_mid.json + state 'brainweather_mid'; data/skip_slots.json überspringt belegte Slots (brainweather 22.–27.12. 18:00).
  - Abend-Backlog: nur noch 1 Challenge (Idx 26 → 28.12.), danach leer → im Sonntagslauf 20.12. neue Challenge-Folgen ergänzen (oder Abend auch 1%-Test), je nach Zahlen.

- 2026-12-13 (Nutzer, Prinzip «nichts verlieren, was läuft»): **A/B pro Kanal** – Mittag (slot2) = Version vor dem Sonntagslauf (tools/<kanal>_v12.py aus Commit 7fc590a), Abend = neue Version vom 13.12.
  - Kanäle: Kingdom (24 s vs 20 s), Bounce (alt vs Split/20 s), Marble (5–8 Murmeln vs 5–6 + frühe Elimination), JarWorld (alte Biome/Titel vs neu), Which Is More (alt vs Outro 1.0 s/Farben), Country (neuer Turnier-Inhalt, aber 22.5 s vs 18.5 s). Brain Weather: Mittag 1%-Test / Abend Challenge. Two Paths hat bereits A/B (gerade/ungerade «mystery»). Pixel Cut: nur neue Motive/konkrete Titel, kein A/B nötig.
  - 36 Mittags-Shorts 16.–21.12. neu in alter Version gerendert und eingeplant; die 30 dort geplanten neuen Versionen (ohne Country) auf den Abend 22.–27.12. verschoben (nicht gelöscht). Country: die 6 neuen Mittags-Folgen ersetzt durch dieselben Folgen in 22.5 s (gleiche Turnier-Parts, sonst doppelte «Part X»).
  - produce.py: AB_OLD – slot2 rendert mit *_v12-Modulen; data/skip_slots.json: Abend 22.–27.12. für whichismore/kingdom/jarworld/marble/bounce belegt.
  - Auswertung: ab ~23.12. (1 Woche Daten) Mittag vs Abend pro Kanal vergleichen (Aufrufe pro Short, angesehen-statt-weggewischt, Ø Wiedergabe). Achtung: Uhrzeit ist mitvermischt (Mittag 12–14 Uhr vs Abend 17–21 Uhr) → nach 1 Woche Slots tauschen (alt abends / neu mittags) für sauberen Vergleich. Gewinner bleibt.
- 2026-12-13 (Tageslauf): Pixel Cut 14.12. Titel geändert (vage → konkret): 13:40 "Guess Before The Knife Finishes" → "Can You Guess It By Cut 9?", 20:00 "Guess The Picture – Hint In The Video" → "How Many Cuts Do You Need? Guess Early" (Grund: 3 vage Titel = Null-Starts).

- 2026-12-15 (Nutzer, Zuschauerkommentar «add by how much it increases»): The Bounce Lab, Modus «grow» in der NEUEN Version (bounce.py; Abend + 08:40-Slot): fester Zuwachs pro Aufprall (Radius +N px, N automatisch so gewählt, dass der Ball rechtzeitig voll wird), Einblendung «EVERY BOUNCE: RADIUS +N PX», Zähler FILLED in % der Fläche + BOUNCES, Schluss «Full after X bounces!», Beschreibung nennt N. Alte Mittags-Version (bounce_v12) unverändert → A/B.
  - 5 bereits geplante neue grow-Shorts (17.12. 08:40, 19.12., 21.12. 08:40, 22.12., 26.12.) neu gerendert und ersetzt (gleiche Zeiten/Titel).

- 2026-12-15 (Tageslauf): Titel-Pools Kingdom v12 und Marble v12 (Mittag/A/B alt) waren bei 2 Shorts/Tag in 14 Tagen erschöpft (Duplikat-Schutz lief ins Leere → 23.12. hätte "7 Colors, 1 Island, 1 Winner" (11.12.) bzw. "The Ending Is Crazy" (13.12.) wiederholt). Je 3 neue Titel ergänzt (nur Titel, kein Format → kein A/B nötig), 23.12.-Titel ersetzt. Pixel Cut Titelvorlage "Guess Animal Before Cut 9" → "Guess The Animal Before Cut 9".
- 2026-12-15: Instagram läuft über Nimply. Medien-Upload nur über jsDelivr-URL (https://cdn.jsdelivr.net/gh/gzimademi3-max/channel-media@<sha>/media/<datei>); raw.githubusercontent liefert falschen Content-Type → Nimply-Typ DOCUMENT → Reel abgelehnt.

- 2026-12-15 (Nutzer): **The Money Fork vorerst nur Shorts, 2/Tag** (14:00 + 20:30 UTC), keine langen Folgen, bis Abos da sind. Neuer Generator tools/moneyfork.py (Podcast-Clip ~26 s: Alex vs Sam, Kokoro-Stimmen, wachsender Chart, berechnete Zahlen, Schluss «A or B?»), Backlog data/moneyfork.json (16 Szenarien, alle für 16.–23.12. verbraucht → täglicher Lauf füllt nach). produce.py CH/SLOT2 "moneyfork". Tägliche Aufgabe angepasst.

- 2026-12-16 (Tageslauf): Pick A Country – Argentinien-Flagge bekommt die "Sonne des Mai" (neuer Flaggentyp "arg" in tools/country.py + country_v12.py; Bugfix nach Zuschauerkommentar "Arg has no sun", kein Format-Wechsel → beide Versionen). Wirkt ab Produktion 24.12. abends.
- 2026-12-16: Bounce v12 Titel-Pool (grow) erschöpft → 3 neue Titel; 24.12. 13:20 "How Many Bounces To Fill The Circle?" (Duplikat 15./19.12.) → "Guess Now: How Many Bounces Until It's Full?".
- 2026-12-16: data/moneyfork.json +10 Szenarien (Weihnachtsgeschenke, Studienkredit, Pool, Timeshare, First Class, Tagesgeld/HYSA, Verlobungsring, Solar, Untermiete, Gaming-Setup).

- 2026-12-18 (Nutzer: «so umsetzen wie Fable 5.2 gesagt hat», log/fable_2026-12-18.md):
  - **JarWorld pausiert → derselbe YouTube-Kanal heisst jetzt «Track The Ball»** (@TrackTheBallGame, neues Profilbild, Banner entfernt). Generator tools/trackball.py (Hütchenspiel, 3 Levels 3/4/5 Becher, ~23 s). produce.py-Schlüssel "trackball" (17:30 + 12:00 UTC). 16 Shorts 19.–27.12. geplant.
  - **The Money Fork pausiert → derselbe Kanal heisst jetzt «Spot It Fast Puzzles»** («Spot It Fast» war als Name gesperrt; Alias @SpotItFastGame-h9w, neues Profilbild, Banner entfernt). Generator tools/spotit.py (Odd-one-out-Emoji-Raster, 3 Runden, ~21 s). Schlüssel "spotit" (20:30 + 14:00 UTC). 15 Shorts 18.–25.12. geplant.
  - Alte, noch nicht veröffentlichte JarWorld-/Money-Fork-Posts 18.–27.12. in Postiz ersetzt (neu geplant vor dem Löschen; in log/scheduled.json als REPLACED markiert). Veröffentlichte Videos bleiben online. Alte Generatoren (jarworld.py, moneyfork.py, data/moneyfork.json) bleiben im Repo.
  - **Pixel Cut + Pick A Country ab 24.12. 3 Shorts/Tag** (SLOT3 08:00 / 08:20 UTC, SLOT3_FROM in produce.py). Country-Slot3 = Einzelfolge «Last One Standing» ohne Serie (eigene Titel; Champion-Kette ignoriert 08:xx). 24.+25.12. geplant.
  - Beobachten mit Messlatte: Two Paths bis 23.12. (Median 1 Tag ≥ 600 + ≥3 Abos, sonst Ersatz «Guess The Country Shape»), Brain Weather bis 23.12. (Median ≥ 500, sonst «Eyes Lie»), Which Is More bis 30.12. (Median ≥ 800). Marble = Wackelkandidat (Weiterschau 32,8 %).

- 2026-12-18 (Tageslauf):
  - Brain Weather Mittag ab 26.12.: neutraler «SELF TEST» statt «THE 1% TEST» (Label, Ergebnis «5/5 = ON FIRE» statt «TOP 1%», Titel/Beschreibung/Tags ohne 1%-Behauptung); Titel der Reserve-Folgen umformuliert. Video-DB-Variante ab 26.12. «selftest». Bereits geplante 1%-Titel (20./21./23.12.) unverändert.
  - Titel-Dubletten (<= 14 Tage) in 5 geplanten Posts per postSettingsTool ersetzt: Bounce 19.12. 13:20, Marble 19./20./21.12. 12:40, Kingdom 22.12. 17:00 (nur Titel).
  - tools/videodb.py: Bugfix – Mittags-Shorts ab 22.12. (Dateiname ohne «_v12») wurden als «neu» statt «alt_v12» gezählt, hätte die A/B-Auswertung verfälscht; REPLACED-Einträge zählen nicht mehr, Titel werden aufgefrischt.
  - data/skip_slots.json: trackball 26./27.12. 17:30 (schon geplant) ergänzt. Which Is More «Ocean Animals»: Pottwal-Runde (Wert zu tief für einen Rekordvergleich) aus den 3 gezeigten Runden verschoben. Brain Weather Abend +4 Challenge-Folgen (Reserve 5).
- 2026-12-19 (Nutzer: Limits sinnvoll nutzen für mehr Daten, Maximum nie überschreiten):
  - produce.py: 3. Slot für Kingdom, Marble, Track The Ball, Spot It Fast ab 27.12.; harte Grenzen 4/Kanal/Tag und 90/Tag total (limit_hit).
  - produce.py + tools/videodb.py: ab 28.12. A/B-Versionen tauschen jeden zweiten Tag den Slot (Which Is More ab 31.12.); Report um «Kanal+Slot+Variante» ergänzt. Test-Render der 4 neuen Slots ok (nicht geplant).
- 2026-12-19 nachmittags (Nutzer: «ab heute», Stop für lange Videos aufgehoben):
  - 8 Zusatz-Shorts heute + 50 für 20.–26.12. geplant; Slot 4 (Bounce, Pixel Cut); --plan/--slot4/--time in produce.py.
  - longs.py + tools/country_long.py (World Flag Championship, 30 Länder, 9 Kämpfe, 8:20); Kingdom lang #2 (19.12.) und Country lang #1 (20.12.) geplant.
  - Pixel Cut: 16 neue Motive (tools/pixelcut_scenes2.py, total 32); viele neue Titel für alle 7 Kanäle; Titel-Fehler bei Kategorien («Which That Flies») behoben.
  - Country: Titelverteidiger-Kette ignoriert jetzt Zusatz-Shorts auch in country_v12.py (Fehler hätte falsche Champions ergeben).
- 2026-12-19 abends: Kingdom «relief» (Relief-Insel, gleicher Start, weiche Grenzen, Ereignisse, Rangliste oben) und Bounce «glow» (Leucht-Stil, Ball nur durch Lücken) als A/B ab 20.12.; 14 alte Shorts auf 27.–30.12. verschoben. Erkenntnis: eigene Vorlagen regelmässig mit den besten Videos der Nische vergleichen (Optik, Lesbarkeit, Fairness), nicht nur Menge/Titel/Uhrzeit.
- 2026-12-19 nachmittags: Neuer Qualitätsstandard auf allen Slots von 7 Kanälen (Nutzerentscheid). 156 Shorts 19.–26.12. ausgetauscht/neu geplant, 5 neue Generatoren + bounce_glow2, gemeinsame Physik sim2d.c. Spot It: Paare nach gemessener Ähnlichkeit. Hochladen über Zweig media-tmp. Country: Sieger werden gespeichert.
- 2026-12-19 abends: Lange Videos auf neuen Standard umgestellt (country_long_glow.py, kingdom_long_relief.py, longkit.py; arena-Funktion in sim2d.c). Geplante Longs 20.12. (Country, 8:07) und 21.12. (Kingdom, 8:20) ersetzt, alte Posts danach gelöscht. Auswertung: Aufrufe nach 7 Tagen gegen die Longs vom 16./19.12. (alter Stil).
- 2026-12-19 spätabends: Rendern beschleunigt bei bitgleichem Ergebnis: tools/draw.c (Einblenden/Abdunkeln in C), Schriftgrössen/Tafeln gemerkt, Startwert-Suche auf 2 Kernen mit frühem Abbruch. Country lang 721 → 460 s, Kingdom lang 448 → 314 s. Geprüft: Einzelbilder, Ton und Kingdom-Videospur identisch, 6 Short-Generatoren identisch. Kodier-Einstellungen bewusst NICHT schneller gestellt (kostet Schärfe); grösster Rest der Zeit ist das Kodieren.

- 2026-12-19 (Tageslauf):
  - produce.py: Termine, die in log/scheduled.json oder im laufenden Manifest schon stehen, werden beim Rendern übersprungen. Vorher prüfte das nur data/skip_slots.json; der Abend-Durchlauf hätte Track The Ball 17:30 und Marble 18:30 am 27.12. doppelt geplant.
  - tools/common.py block_sprite: Schrift wird jetzt auch verkleinert, wenn ein einzelnes langes Wort zu breit ist (vorher links/rechts abgeschnitten, z. B. «Leatherback», «Liechtenstein», früher «Earth's circumference»). Betroffene geplante Which-Is-More-Videos 23.12. und 24.12. 11:00 neu gerendert und ausgetauscht.
  - tools/kingdom_relief.py: Titel «Two Kingdoms Left… Is Yours One?» → «Can Your Color Outlast The Others?» (am Schluss waren noch 3 Reiche übrig).
  - data/brainweather_mid.json: +4 neutrale Selbsttests.

- 2026-12-20 (Sonntagslauf):
  - Neu tools/bounce_rings.py (Variante «rings») und tools/spotit_flip.py (Variante «flip», nutzt spotit_glow mit turn=True) als A/B aus dem Viral Radar, ab 28.12. je 1 Slot/Tag (produce.py AB_TEST). tools/videodb.py erkennt beide. spotit_glow unverändert für alle übrigen Folgen (4 Einzelbilder bitgleich geprüft). glowkit.render hat neu einen optionalen Wert crf (Standard 20 wie bisher; bounce_rings 25, sonst über 20 MB).
  - Dritte Radar-Idee (Pixel Cut «bei welchem Schnitt?») nicht als A/B: Schlussbild «Which cut did you know it?» und Titel «Comment The Cut Where You Knew It» gibt es schon.
  - Marble «Glasboden» und Kingdom «Insel schrumpft» zurückgestellt bis nach dem 27.12. (Stil-Auswertung nicht vermischen). Two Paths / Brain Weather / Which Is More: nur Ideen notiert.
  - data/whichismore.json +2 Sets (Melting Points, Waterfalls), Zahlen auf den Quellseiten nachgelesen; Rest 12. Two Paths 9, Brain Weather 5/6: reicht bis zum Entscheid am 23.12., nicht aufgefüllt.
- 2026-12-20 vormittags (Nutzer):
  - Lange Videos nur noch 1 pro Woche (sonntags). Vier geplante Termine 21.–24.12. verschoben: 27.12. und 03.01. neu geplant, 10.01. und 17.01. in log/long_vorrat.json. longs.py angepasst.
  - Fünf unbelegte Titel per postSettingsTool ersetzt (nur Titel, Video und Beschreibung unverändert): Brain Weather 20./21./23.12. 12:20, Which Is More 21./25.12. 11:00. tools/whichismore_v12.py: Titel «Only Smart People Get 3/3» durch «Can You Get 3/3?» ersetzt.
- 2026-12-20 (Nutzer, nach Retention-Analyse log/retention_2026-12-20.md): «auf alle Shorts umsetzen», kein A/B (Daten aus 14 Kurven eindeutig). Regeln:
  1. Harter Schnitt max. ~1.3 s nach dem Ergebnis (Kingdom 20→18.3 s, Bounce letzter Ring +1.3 s, Marble/Bounce-grow/split Ende +1.3 s, Country +1.5 s, Pixel Cut +1.5 s, Spot It Ende 1.0 s, Track The Ball Ende 1.0 s, Two Paths 14→11.3 s, Which Is More Outro 0.5 s, Brain Weather 24→19.4 s).
  2./3. Marble: Rennen startet ohne Wartezeit (T0 0), Suche bevorzugt das erste Aus bei ~3.6 s statt 5.2 s.
  Alle geplanten Shorts ab 20.12. 11:00 UTC mit rr3.py neu gerendert und per postAttachmentsTool ausgetauscht (Titel, Beschreibung, Uhrzeit unverändert; log/scheduled.json "rr"). Ausnahme: Country-Serienfolgen, bei denen die heutige Simulation einen anderen Sieger ergibt als beim Erstrender (Serienkette/Folgetitel) – diese bleiben im alten Schnitt.
- 2026-12-20 (Nutzer: «Hook wie Spot It, gleich zur Sache, kein Vorspiel»): Startverzögerungen entfernt – Pixel Cut erster Schnitt 0.35→0.06 s und erste 4 Schnitte schneller (0.80→0.62 s), Track The Ball Zeigen 1.0→0.55 s, Brain Weather erste Aussage 0.6→0.15 s, Two Paths Kurve startet schon in Bewegung (T0 −0.9), Country Kampf startet 0.5→0.15 s. Bounce, Marble (seit heute), Spot It, Which Is More starten bereits sofort. Gilt für alle neu produzierten Shorts.
- 2026-12-20: tools/retention/ neu (Zuschauerbindung aus Studio-CSV oder Screenshot auswerten, Anleitung in SKILL.md; nach yt-retention von Jake Schincariol, MIT). Nutzer liefert die Dateien.
- 2026-12-20 13:25 ERLEDIGT (Chat «YouTube-Kanal/Zuschauerbindung», 23 Kurven: log/retention_2026-12-20.jsonl + _b.jsonl):
  - bounce_glow2 «grow»: jeder Aufprall füllt gleich viel FLÄCHE dazu, Start grösser/schneller: erster Aufprall ~0.25 s (vorher 0.8–1.4), 12–15 % voll nach 4 s (vorher 1–2 %), Ende unverändert ~16.6 s.
  - spotit_glow: Auflösung nach Runde 1 und 2 nur 0.9 s (vorher 1.7), Länge 21.1 → 19.5 s. Gilt automatisch auch für den A/B-Test «flip» ab 28.12.
  - 31 geplante Shorts bis 27.12. ersetzt (8 Bounce grow, 23 Spot It), Titel/Uhrzeiten unverändert. Ringe-Format und alle anderen Kanäle nicht angefasst. Hochgeladen über eigenen Zweig media-tmp-b, damit sich parallele Chats nicht überschreiben.
  - LESEHILFE Kurven: Der Knick bei ~4 s kommt bei fast allen Formaten an derselben Stelle (Bindung zählt nur engaged views) -> nicht als «zu wenig Action» deuten. Vergleichen: Wert bei 9 s geteilt durch Wert bei 4 s (Pixel Cut 0.80, Brain Weather 0.59). Hook = «angesehen statt weggewischt».
  - Prüfen ab ~23.12.: neue Kurven dieser zwei Formate gegen die alten.
- 2026-12-20 (Nutzer: «mach beides», Serie egal): Pick A Kingdom startet mitten in der Action (OFF 2.0 s: Karte schon in Bewegung, erstes Ereignis nach ~1 s, Overlays in Videozeit, Dauer 16.3 s). Alle 130 geplanten Shorts von Pixel Cut, Track The Ball, Brain Weather, Two Paths, Kingdom und Country ab 20.12. 12:20 UTC neu gerendert und ausgetauscht, Country inkl. Serienfolgen (Nutzer: fällt nicht auf). Gezeigte Sieger in log/scheduled.json "winner" nachgetragen, damit die Serienkette ab 28.12. vom tatsächlich gezeigten Sieger weiterläuft.
- 2026-12-20 14:30: TEST Direkt-Upload ohne Postiz/VPS vorbereitet (tools/yt_upload.py, .github/workflows/yt-upload.yml, uploads/test.json; Kanal Track The Ball, 1 Short, geplant 21.12. 19:00 UTC). Wartet auf Secrets des Nutzers. Postiz läuft unverändert weiter.
- 2026-12-20 14:42: Direkt-Upload OK (Lauf 50632625528): Video qE0sLSSqtB0 liegt privat auf Track The Ball, publishAt 21.12. 19:00 UTC. NICHT in Postiz (kein Fehler beim Abgleich). Offen: wird es um 19:00 UTC wirklich öffentlich? Start: gh api -X POST repos/<repo>/actions/workflows/yt-upload.yml/dispatches -f ref=main -f 'inputs[auftrag]=<datei>.json'. Erst nach bestandenem Test über Umstellung aller Kanäle entscheiden (Nutzer).
- 2026-12-20 15:15: DIREKT-UPLOAD-TEST BESTANDEN: oo4EkmLaZmA (Termin 15:05 Zürich) wurde von YouTube selbst veröffentlicht, 38 Aufrufe und 1 fremder Kommentar nach ~8 Min. qE0sLSSqtB0 folgt 21.12. 20:00 als zweite Bestätigung.
  - VORSCHLAG an den Nutzer (noch kein Entscheid): Postiz/VPS bis 11.01.2027 ablösen. Lager bei GitHub (fertige Videos 8 Tage voraus), GitHub-Zeitplan lädt jeden Abend nur die Shorts des nächsten Tages hoch. 9 weitere Kanäle freigeben, Scopes youtube.upload + youtube.readonly + yt-analytics.readonly (Zuschauerbindung automatisch holen), Track The Ball einmal neu freigeben.
- 2026-12-20 16:00: Alle 10 Kanäle für Direkt-Upload + Statistik freigegeben (Nutzer). Lager, Tagesupload und Zahlen laufen über GitHub Actions. Track The Ball ab 22.12. umgestellt (18 Shorts 22.–27.12. im Lager), Regeln in log/stats.md «DIREKT-UPLOAD OHNE POSTIZ».
- 2026-12-20 16:10 (Nutzer: «Shorts für heute schon umstellen»): 5 Shorts von heute Abend direkt zu YouTube geladen und danach aus Postiz gelöscht: Kingdom 17:00, Track The Ball 17:30, Bounce 19:30, Spot It 20:30, Pixel Cut 21:10 UTC (Felder via/youtube_id im Log). Abendlauf: prüfen, dass sie öffentlich sind (TubeAlfred youtube_videos_batch); sie fehlen in Postiz absichtlich, NICHT neu planen.
- 2026-12-20 16:30 (Nutzer: fast gleiche Folgen hintereinander): Spot It Fast hatte nur 10 Paare je Runde; Folge 20.12. 09:00 (4 Aufrufe) teilte 2 von 3 Runden mit der Folge davor (7'415). Neu 41 Paare je Runde, Auswahl nach Sendereihenfolge (data/spotit_order.json), Smileys nie zweimal hintereinander, 8 Farbwelten, wechselnde Texte. Alle 21 geplanten Shorts 21.–27.12. sind ersetzt. Vermutung, kein Beweis: Beinahe-Doppelgänger werden nicht ausgespielt.

## 20.12.2026 17:00 Ähnliche Folgen hintereinander: alle Kanäle geprüft (Chat «Youtube Kanal»)
- Track The Ball: nur 4 Farbwelten, 7-mal gleiche Farbe in benachbarten Shorts -> 8 Farbwelten, Wahl nach Sendereihenfolge (glowkit.farbe/merke, aus Datum + Slot). 21 Shorts 21.–27.12. ersetzt (Postiz UND Lager 22.–27.12.). Ablauf der Becher unverändert.
- Marble, Country, Bounce (rings/grow/multi/119+): ebenfalls 8 Farbwelten nach Sendereihenfolge, wirkt ab der nächsten Produktion. Geplante Shorts bis 27.12. NICHT getauscht (keine gleichen Nachbarn).
- Which Is More: 6 Sets (16,18,20,22,24,26) waren durch den A/B-Tausch doppelt geplant (gleiche Fragen nach 6 Tagen) -> ersetzt durch Sets 33–38, Stil unverändert (ab=new), state whichismore=39. Vorrat: Sets 39–44, vor dem 30.12. auffüllen, falls der Kanal bleibt.
- REGEL: Beim Einplanen prüfen: kein Thema/Set doppelt innerhalb von 4 Wochen, keine gleiche Farbwelt in benachbarten Shorts.
- Pixel Cut, Kingdom, Spot It (heute schon), Two Paths, Brain Weather: in Ordnung, unverändert.

## 20.12.2026 17:20–18:20 Überall 4 Shorts/Tag, keine Longs (Chat «Youtube Kanal», ERLEDIGT)
- Longs 27.12. und 3.1. aus Postiz gelöscht, longs.py gesperrt, Erinnerung «Ähnliches Video» ausgeschaltet.
- SLOT4 für alle (21:00–22:30 UTC), SLOT3 neu auch für Which Is More 09:10, Two Paths 09:20, Brain Weather 09:30. SLOT34_BIS 24.12. für diese drei. AB_TEST Spot It: 4 Slots.
- 52 zusätzliche Shorts 21.–27.12.: 46 in Postiz, 6 Track The Ball im Lager (nur dort, KEIN Zwilling in Postiz: fällt der Direkt-Upload aus, diese 21:50-Shorts von Hand nach Postiz planen).
- Vorrat: Which Is More 0, Two Paths 3, Brain Weather 2 + 3 (mid).
- tools/auswertung.py neu (Regelkreis).
- Titellisten erweitert (4/Tag braucht ~56 Titel in 14 Tagen): Marble 60, Kingdom 57, Track The Ball 58, Spot It 58, Bounce 2x18. 7 doppelte Marble-Titel 21.–27.12. ersetzt. Nach jeder Produktion Titel auf Doppel pruefen; produce.py meldet es nicht, wenn die Liste leer ist.
- 20.12. 17:45: Prüfung Which Is More vom 30.12. auf den 23.12. vorgezogen (Nutzer).

## 20.12.2026 18:40–19:10 Ein Lauf statt zwei (Nutzer: «einmal am Mittwoch und einmal am Sonntag»)
- Täglicher Lauf und Sonntagslauf zu EINER Aufgabe zusammengelegt (Mi + So 21:37 Zürich). Gültige Regeln neu in log/regeln.md, dort neue Entscheide eintragen.
- tools/zahlen_db.py neu: trägt alle Tageszahlen aus yt-status in log/videos.csv nach (Werte nach 1/3/7 Tagen bleiben richtig, auch ohne täglichen Lauf).
- Track The Ball 22.–27.12.: alle 24 Shorts schon heute direkt zu YouTube hochgeladen (privat mit Termin), danach die 18 Zwillinge in Postiz (Kanal JarWorld) gelöscht. Die 3 vom 21.12. (08:50, 12:00, 17:30 UTC) laufen noch über Postiz. Die tägliche «Abendkontrolle» entfällt damit.
- Track The Ball 21.12. 21:50 UTC gesperrt (skip_slots): an diesem Tag läuft schon das Testvideo qE0sLSSqtB0 um 19:00 UTC als viertes.
- 20.12.2026 abends (Nutzer, Anpassung): Aufgabe läuft wieder täglich 21:37, aber still: prüfen + genau einen Tag produzieren. Bericht, Instagram und Kommentare nur Mi + So, Analyse nur So. Meldung sonst nur bei Fehlern (log/regeln.md Abschnitt 1 und 1a, log/fehler.json).
- 20.12.2026 abends (Nutzer): Umzug weg von Postiz darf der Lauf selbst planen, sobald stabil. Bedingungen und Ablauf: log/regeln.md Abschnitt 9. Die frühere Vorgabe «nur mit Ja des Nutzers» pro Kanal entfällt damit. 5 erledigte Aufgaben gelöscht.

## 20.12.2026 19:00–19:20 Widersprüche bereinigt (Nutzer: «gibt es Überschneidungen oder Widersprüche»)
- log/regeln.md ergänzt: Qualitätsstandard, Schnitt-Regeln, Abwechslung, Zielwerte, Erfolgskriterien der Tests, Country-Sieger, VPS-Webseite. Alte Regelblöcke aus stats.md nach log/archiv_regeln_bis_2026-12-20.md verschoben.
- Die drei Kanäle mit offenem Entscheid: ab 24.12. eigener Ablauf (vorher widersprachen sich regeln.md und die Erinnerung vom 23.12.).
- bounce_rings: endete erst 2,9 s nach dem Ergebnis → 1,35 s. spotit_flip: eigene 5 Farbwelten (nie gleich wie die Nachbarn), 18 statt 12 Titel.
- produce.py: ab 28.12. keine *_v12-Versionen mehr (auch Which Is More). videodb.py: Slots 09:10–09:30 = slot3 und 21:20–22:30 = slot4 (zählten als «abend»), Which Is More ab 28.12. nicht mehr als «alt_v12».
- 20.12.2026 abends: Webseite pickasim.tech vom VPS zu GitHub Pages umgezogen (Details log/regeln.md Abschnitt 9, Punkt 7).

- 20.12.2026 abends (Nutzer): Instagram-Test «neuer Stil» 23.12.–05.01.: 19:00 Kingdom/Marble, 20:00 Spot It/Bounce, nur Varianten relief/glow/glow2/rings/flip. Auswertung 06.01. (Median ≥ 300 oder neue Follower, sonst 1 Reel pro Tag). Regeln: log/regeln.md Abschnitt 8.

- 20.12.2026 abends: google/Code.gs + tools/google_upload.py gebaut (Upload über Apps Script des Nutzers, nimmt nur Videos mit Fingerabdruck aus lager/google.json an). Lokal gegen nachgebautes YouTube geprüft, echter Test steht aus. Läufe benutzen es noch nicht (log/regeln.md 9.9).

- 20.12.2026 20:25: Google-Upload echt getestet: Track The Ball 28.12. 17:30 UTC (J45i4ixqGzw) privat mit Termin hochgeladen, zweiter Aufruf «schon da». Ab dem Lauf vom 20.12. 21:37 nimmt Track The Ball diesen Weg, GitHub-Lager ist Ersatz. yt-upload.yml: fehlendes Lager ist kein Fehler mehr.

- 20.12.2026 21:00: Instagram ohne VPS: tools/nochmal.py (gleiches Video nochmals herstellen, bitgleich bei trackball_glow_0025/0033) + direkter Upload zu Nimply getestet (Testdatei test_direkt.mp4 liegt ungenutzt in der Nimply-Mediathek). Regeln Abschnitt 8 und 9.5.

- 20.12.2026 abends (Nutzer: «Short-Produktion schneller, alle Regeln und Qualität einhalten»): Rechnen beschleunigt, Ergebnis bitgleich geprüft (alle 4 Slots von Kingdom, Marble, Country, Spot It, Track The Ball, Pixel Cut, Bounce rings/glow, dazu Two Paths, Brain Weather; Suche Marble/Country je 5 Folgen bitgleich).
  - Kingdom 69 → 26 s pro Short: Voronoi-Start, Kartenfarben, Texte und Kästen in C (tools/draw.c), Suche bricht ab, sobald score() den Verlauf sicher verwirft.
  - Country 28 → 18 s: Suche stoppt beim Sieger bzw. bei sicherem Verwerfen (sim2d.c country quick), Ablauf wird nur noch einmal gerechnet (country_glow.battle).
  - Marble 41 → 35 s: Suche bricht bei sicherem Verwerfen ab (sim2d.c marble quick).
  - Two Paths 42 → 12 s: Weichzeichner nur noch um die Kurve.
  - Gesamt pro Tag (rund 34 Shorts): etwa 14,5 → 9,3 Minuten reine Rechenzeit.
  - Gefunden, schon vorher so: Bounce «glow2» (multi) ist nicht ganz bitgleich wiederholbar (einige Bilder kurz vor Schluss, kleine Pixelunterschiede). Folge: tools/nochmal.py liefert dort ein fast gleiches Video. Ursache noch offen.

- 20.12.2026 21:37-Lauf: 28.12. für die 7 Spielkanäle produziert (26 Shorts), Track The Ball erstmals im täglichen Lauf über Google (3/3 hochgeladen, Lauf 1 von 3 für «stabil»). Instagram 23.12. geplant (Kingdom, Spot It). Webseite-Prüfung nicht möglich (pickasim.tech im Netz dieses Laufs gesperrt).

## 21.12.2026 17:40 TEST «Erste Sekunde» bei Kingdom (Nutzer: «mach es bei einem Kanal für die nächsten Shorts»)
Anlass: Studio zeigt Spot It > 60 % «bis zum Ende angesehen», alle anderen knapp unter 50 % (Kingdom 21.12.: 47,6 %). Spot-It-Short mit 12k nach wenigen Stunden.
Änderung (kingdom_relief.py, nur wenn ep["hook"]): erste 2,1 s ohne Rangliste und ohne Meldungen, Farbnamen gross auf der Karte, Countdown 3-2-1 unter «PICK A COLOR!». Danach unverändert.
Getestet: Kingdom 21.12. 17:00 UTC (0011) und 21:30 UTC (0026) in Postiz ersetzt (log/scheduled.json "test": "hook1").
Auswertung: Nutzer schaut in Studio «bis zum Ende angesehen vs. weggewischt» nach einigen Stunden; Vergleich mit den Kingdom-Shorts ohne Test (heute 47,6 %). Besser -> auf alle Kingdom-Slots und Prinzip auf andere Kanäle übertragen.

## 21.12.2026 19:30 Hook-Studie (Nutzer: «schau dir 500–1000 Shorts aus unseren Nischen an»)
968 fremde Shorts, 636 ausgewertet (erstes Bild via i.ytimg.com frame0.jpg, freigegeben vom Nutzer; Zahlen via Workflow yt-fremd.yml / tools/yt_fremd.py, videos.list mit eigenem Token). Ergebnis: Projekt-Doc claude/hook-studie-2026-12-21.md, Daten log/hooks/.
Kernaussage: ein Hauptelement mit grosser Zahl, wenig Oberfläche, echte Namen statt erfundener, Frage als Herausforderung. Unser Neon-Spiel-UI-Stil ähnelt dem schwächsten Viertel. Tests je ein Kanal nacheinander, Nutzer entscheidet.
- 21.12. 19:10 ERGEBNIS Kingdom-Test hook1 (17:00 UTC): nach 1 h 35,5 % bis zum Ende angesehen (44 engaged views) gegen 47,6 % ohne Test -> VERWORFEN. 21:30-Short auf Originalvideo zurückgesetzt. Vermutung: Countdown signalisiert «warten», ohne Rangliste fehlt der Einsatz. Hook-Studie: erfundene Farbreiche sind die eigentliche Schwäche der Nische. Code bleibt (nur aktiv mit ep["hook"]).
- 21.12. 19:15 TEST Marble hook-fable1 (Nutzer: «Fable 5.2 soll das machen», Short 18:30 UTC, marble_glow_0007): von Fable 5.2 gebaut (marble_glow.py HOOK, nur bei ep["hook"]): «PICK ONE» gross, 6 Kugeln gross in Reihe, «DON'T SWITCH!», Rennen läuft ab Bild 1, Reihe fliegt bei 1,0–1,45 s in die Rangliste. Titel neu «Pick One Marble And DON'T Switch. Who Wins?». Vergleich: Marble-Start ~35 % (engaged/views), Studio «bis zum Ende angesehen» der anderen Marble-Shorts.
- 21.12. 20:45 ERGEBNIS Marble-Test hook-fable1 (18:30 UTC): Studio 21,7 % bis zum Ende angesehen / 78,3 % weggewischt (wenige Impressionen) gegen ~35 % Start-Quote sonst -> VERWORFEN. Zweiter gescheiterter Text-Hook nach Kingdom. LEHRE: grosse Text-Overlays am Anfang verdecken/verdrängen die Action und wirken wie Werbung -> schlechter. Keine weiteren Text-Overlay-Hooks. Nächste Idee (nicht umgesetzt): erste Sekunde = spannendster Moment der Simulation selbst (Vorschau aufs Finale), Text klein.
- 21.12. 20:55 TEST Pixel Cut hook-start3 (20:00 UTC, pixelcut_glow_0023, Nutzer: «bau es hier ein»): erste 1,75 s abgeschnitten -> Video startet bei «CUT 3 OF 14» mit ersten Farben statt leerer grauer Fläche; kein zusätzlicher Text (Lehre aus Kingdom/Marble). Titel korrigiert: alter Titel «Blurry Animal» passte nicht (Bild = Haushaltsgegenstand) -> «Can You Guess It Before The Last Cut?». Vergleich: Pixel Cut Studio «bis zum Ende angesehen» der anderen Shorts (Start-Quote ~49 %).
- 21.12. 20:55 HINWEIS (Nutzer, Screenshot YouTube-Hilfeforum, «Bekanntes Problem»): YouTube meldet Shorts mit 0 Aufrufen / plötzlichem Rückgang von Aufrufen und Impressionen, Lösung in Arbeit. Folgen: Tests vom 21.12. (Kingdom, Marble verworfen; Pixel Cut läuft) und die 0-Aufrufe-Shorts von Two Paths/Which Is More/Brain Weather seit 19.12. sind evtl. verfälscht. Bei Auswertungen (23.12.) Zeitraum des Problems berücksichtigen; verworfene Hook-Ideen ggf. nach Behebung nochmals testen.

- 21.12.2026 21:37-Lauf (Montag, still): Prüfung ohne Fehler (Postiz 20.–30.12. ohne Fehler/Doppel/verpasste Termine, 10 Integrationen, Nimply HEALTHY, Zahlen-Datei 21.12. ohne «fehler», Track-The-Ball-Lager 22.–27.12. hochgeladen). 29.12. für die 7 Spielkanäle produziert (28 Shorts): 24 in Postiz, Track The Ball 4/4 über Google hochgeladen (Lauf 2 von 3 für «stabil»). Webseiten-Prüfung pickasim.tech nicht möglich (WebFetch-Freigabe nicht beantwortet).
- 21.12.2026 22:30: Webseite pickasim.tech: laut Screenshot des Nutzers DNS check successful und «Enforce HTTPS» aktiv. Tägliche Prüfung entfällt (log/regeln.md 9.7).

## 22.12.2026 00:30 Zusammenarbeit mit Antigravity (Projekt-Doc claude/antigravity-zusammenarbeit.md)
- 22.12.: je 1 Short ersetzt durch Figuren-Format (variant "figur"): Which Is More 16:00 UTC, Two Paths 16:30 UTC, Brain Weather 18:00 UTC. Einzelvideos, fertig produziert, KEIN Generator in produce.py. Nicht löschen oder ersetzen. Beim Entscheid vom 23.12. als möglichen Ersatz dieser drei Kanäle vorlegen (Nutzer findet sie gut), Zahlen getrennt nennen.
- Helle Fassungen der Spielkanäle: Test freigegeben (Nutzer 22.12., 00:26) und eingeplant, 32 Shorts ersetzt (Kingdom 7, Country 7, Marble 8, Bounce 10). Regeln in log/regeln.md Abschnitt 4 «HELL». Generatoren tools/*_hell.py, tools/hell.py, tools/ring.c. Bounce: Ballgrösse 20 und TRAP 50, damit frei/gefangen weiter beides möglich ist (mit Ballgrösse 23 kam er immer frei). Ersetzte Videos stehen als REPLACED im Log und lassen sich mit tools/nochmal.py wiederherstellen.
- tools/marble_early.py, tools/country_early.py (erstes Aus früher): fertig, aber nicht aktiv. Normale Ausgabe von marble_glow/country_glow unverändert (ohne ep["early"]).
- 22.12.2026 01:05 Prüfung auf Doppel (Nutzer): Postiz, Direkt-Uploads, Instagram und alter Postiz-Zugang ohne Doppel. Behoben: Country hatte für Slot 3/4 nur 12 Titel, dadurch gleicher Text mit anderen Flaggen (24./25./29.12. umbenannt). Jetzt 32 Titel; produce.py vergleicht Titel ohne Emojis.
- 22.12.2026 WICHTIG für den Entscheid am 23.12.: Der Nutzer sieht das Figuren-Format als neues Format für Which Is More, Two Paths und Brain Weather. Ihm diese Richtung zuerst vorlegen, KEINE anderen Ersatzformate bauen oder Kanäle umbenennen, bevor er entschieden hat.
- 22.12.2026 01:00 ENTSCHEID NUTZER (geht der Aufgabe vom 23.12. vor): Figuren-Format zuerst laufen lassen, dann produzieren. Am 23.12. nur Zahlen melden, nichts ersetzen oder bauen. RESERVIERT: Weitere Folgen macht die Aufgabe vom 24.12., 18:20. Details log/regeln.md Abschnitt 4.
- 2026-12-22 (Nutzer: «Fähigkeiten von ihm lernen, sodass wir ihn nicht mehr brauchen»): log/regie.md (Arbeitsweise für Ideen, Hooks, Regiepläne, Kritik), log/regieplaene/ (alle Pläne von Antigravity), tools/pruefbogen.py (Kontaktbögen 10/4 Bilder pro s, Bewegung, Stillstand, Bildsprünge, Lautstärke). Verankert in log/regeln.md Abschnitt 4. Keine Videos, Termine oder Generatoren geändert.
- 2026-12-22 08:55 (Nutzer «Ja»): Querverweise per @-Erwähnung vorbereitet (data/querverweise.json, produce.py querverweis()), noch «aktiv: false». Einzeltest: Kingdom 22.12. 11:40 UTC «Who Gets Wiped Out First?» gleiches Video, Beschreibung mit @PickAMarbleSims (neuer Postiz-Post cmxyerubz0103lm7pollmp4si, alter cmxugsu4m00e7lm7pg3e5dwg6 entfernt).
- 2026-12-22 13:15 Einzeltest Querverweise: Short 1OMy6k9Cd-I einmal erschienen, öffentlich, 176 Aufrufe nach rund 30 Min. @PickAMarbleSims ist auf der Webseite kein Link, nur Text. Querverweise bleiben aus.

- 22.12.2026 18:00 (Nutzer: «Spot It läuft zu gut, um es für Tests zu nutzen», Absage bestätigt): Test «flip» abgesagt. produce.py AB_TEST ohne spotit. Zwei geplante flip-Shorts (28.12. 09:00 und 29.12. 22:00 UTC) in Postiz durch spotit_glow_0041 und _0042 ersetzt, alte Posts gelöscht, im Log als REPLACED. Regel in log/regeln.md Abschnitt 4.
- 2026-12-22 18:50 Auftrag 013 (Weggewischt-Zahlen, log/weggewischt_2026-12-22.csv): Befunde in log/regie.md Abschnitt 5. Which-Is-More-Schriftfehler (Stonehenge) seit 19.12. behoben, geprüft. VORSCHLAG an Nutzer, wartet auf Ja: The Bounce Lab ab 30.12. 2x wächst, 1x verdoppelt, 1x Ringe pro Tag. Bis zum Ja nichts ändern.

- 2026-12-22 19:10 ÄNDERUNGSPAUSE bis und mit 06.01.2027 (Nutzer: «ja mach das, wir ändern nix mehr»): log/regeln.md Abschnitt 0, geht allem vor. Betrifft auch die Aufgaben vom 23.12. 22:30 und 24.12. 18:20: nur Zahlen melden, nichts bauen, ersetzen oder zusätzlich produzieren. Auftrag 013 (Bounce-Mischung) abgelehnt. Track The Ball «hell» in produce.py auf 07.01. verschoben. Geplante Posts unverändert.

- 22.12.2026 21:37-Lauf (Dienstag, still): Prüfung ohne Fehler (Postiz 21.–30.12. ohne Fehler/Doppel/verpasste Termine, 10 Integrationen, Nimply HEALTHY ohne FAILED, Zahlen-Datei 22.12. ohne «fehler», Track The Ball 23.–27.12. Lager und 28./29.12. Google hochgeladen). 30.12. für die 7 Spielkanäle produziert (28 Shorts, Stil unverändert gemäss Änderungspause): 24 in Postiz, Track The Ball 4/4 über Google (Lauf 3 von 3 ohne Rückfall → Google-Weg stabil nach 9.9). Which Is More, Two Paths, Brain Weather: nichts produziert (bis 23.12. gesperrt, ab 24.12. Fall c).

- 2026-12-23 16:25 STOPP (Nutzer: «die 3 stoppen wir komplett»; geplante auslaufen lassen; Ersatz ab 07.01.): Which Is More, Two Paths, Brain Weather werden nicht mehr produziert (produce.py STOPPED, auch in --plan). Geplante Posts unverändert. Aufgaben vom 23.12. 22:30 und 24.12. 18:20 ausgeschaltet. Regel in log/regeln.md Abschnitt 0.

- 2026-12-23 16:30 UMZUG BESCHLEUNIGT (Nutzer): lager/kanaele.json aktiv_ab=2026-12-31 für spotit, pixelcut, bounce, kingdom, marble, country (erster Tag ohne Postiz-Post). Stufen 1+2 zusammengelegt, Weg Google, Ersatz GitHub. Postiz-Posts bis 30.12. laufen aus. log/regeln.md Abschnitt 9.
- 2026-12-23 16:33 (Nutzer: «plan einfach keine neuen mehr über Postiz ein»): Postiz ist ab sofort für neue Posts gesperrt, auch als Rückfall. log/regeln.md Abschnitt 9.
- 2026-12-23 17:20 Neue Formate gebaut (wim_menge, missing, piece, plinko + rundenkit), in produce.py über data/neue_formate.json gesteuert, noch frei=false. Probevideos an Antigravity (team/1_auftrag/016.md). Einplanen erst nach Freigabe.
- 2026-12-23 18:10 Antigravity 016 umgesetzt: What's Missing (brainweather) und Where Will It Land? (marble) frei ab 25.12., über Google hochgeladen (brainweather 25.–30.12. alle 24 + 31.12. 3 von 4; marble 25.12. 4 + 26.12. 08:30/12:40). Danach meldete YouTube für Marble «exceeded the number of videos they may upload» (Tageslimit des Kanals), auch 1 Brain-Weather-Short am 31.12. Alte Postiz-Posts nur dort gelöscht, wo der neue Upload geklappt hat (12 Posts); Marble 26.12. 18:30/21:40 und 27.–30.12. laufen noch im alten Format (in log/scheduled.json wieder aktiv). NÄCHSTER LAUF: Marble 27.–30.12. im neuen Format nachholen (je Tag: neu hochladen, dann alten Post löschen), Upload-Limit beachten. Studio: Brain Weather heisst jetzt «What's Missing» (Name, Bild, Banner, Beschreibung), Marble neue Beschreibung. Which Is More und Two Paths: v2 in zweiter Prüfung (team/1_auftrag/016b.md).
- 2026-12-23 18:55 Antigravity 016b: Which Is More (wim_menge) und Which Piece Fits (piece, Kanal Two Paths) FREIGEGEBEN, frei ab 25.12., aktiv_ab 25.12. (Google). 56 Shorts gerendert, 13 hochgeladen, dann Google-Projekt-Quota «Video Uploads per day» erschöpft (gilt für ALLE Kanäle bis zum Reset, ca. 09:00 Zürich). Alte Postiz-Posts nur bei gleicher Uhrzeit gelöscht (3), übrige alte bleiben bis zum Ersatz (in log/scheduled.json wieder aktiv). Studio: Two Paths heisst jetzt «Which Piece Fits» (Bild, Banner, Beschreibung), Which Is More neue Beschreibung. OFFEN (NACHHOLEN): Lücken von whichismore/twopaths 25.–31.12. laut produce.py --plan füllen und Marble 26.12. abends bis 30.12. ersetzen, frühester Tag zuerst, über Google; bei Quota-Fehler aufhören und später weiter.
- 2026-12-23 19:15 (Nutzer: «Kannst du die Uploads über GitHub lösen?»): Alle Lücken der 4 neuen Formate 25.–30.12. (54 Shorts) gerendert und ins GitHub-Lager gelegt (lager-2026-12-25 … -30). Der Workflow «YouTube-Tagesupload» lädt jeden Abend (18:10/20:10/03:10 UTC) den nächsten Tag hoch, mit eigenen Zugangsdaten. 27 alte Postiz-Posts zu denselben Terminen stehen noch: data/alte_postiz_ersetzen.json. Je Tag: sobald yt-status uploads/<Tag>.json den neuen Short zum Termin als «hochgeladen»/«schon da» zeigt, den alten Postiz-Post löschen (stündliche Aufgabe). Fehlt der Upload, alten Post stehen lassen und den REPLACED-Eintrag in log/scheduled.json zurücknehmen.
