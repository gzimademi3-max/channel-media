# Viral Radar (Entscheid Nutzer 19.12.2026) – jeden Sonntag

Vorgabe des Nutzers: «Es soll noch beim Thema bleiben, also nicht komplett was Neues.»

## Themen-Regel (geht vor allem anderen)
- Das Spielprinzip jedes Kanals bleibt. Übernommen werden nur Bausteine: Hook, Titelmuster, Länge, Tempo, Regel/Twist, Zähler, Auflösung, Sound.
- Prüffrage: Würde ein bisheriger Zuschauer den Kanal sofort wiedererkennen? Wenn nein → verwerfen, höchstens unter «Nicht passend» notieren.
- Keine neuen Formate, Nischen oder Kanäle aus dem Radar.

| Kanal | Kern, der bleibt |
|---|---|
| bounce | abstrakte Ball-Physik, Ringe, Kettenreaktionen |
| kingdom | Farbe wählen, fiktive Königreiche erobern eine Karte |
| marble | Murmel wählen, Rennen auf Bahnen |
| country | Land wählen, Flaggen-Kugeln, reiner Zufall, keine Politik/Kriege |
| pixelcut | Messer schneidet Pixel, Motiv erraten |
| whichismore | zwei Dinge vergleichen, geprüfte Zahlen |
| trackball | Hütchenspiel, Ball verfolgen, 3 Levels |
| spotit | das abweichende Emoji finden, 3 Runden |
| twopaths | zwei Wege/Personen im Vergleich, keine Anlage-Tipps |
| brainweather | Selbsttest/Challenge, respektvoll, keine unbelegten Quoten |

## Ablauf
1. Pro Kanal 2–4 Konkurrenten mit gleichem Prinzip (Start: Projekt-Dokumente claude/nischen/*.md, sonst youtube_search_query). Handles unten unter «Beobachtete Kanäle» pflegen.
2. TubeAlfred youtube_channel_shorts (nur erste Seite). Höchstens 45 TubeAlfred-Abfragen pro Sonntag. Kein YouTube Studio, kein Browser.
3. Outlier = mindestens 3× Median der Shorts dieses Kanals, möglichst neu (≤ 30 Tage, falls das Datum ersichtlich ist). Bei höchstens 1 Outlier pro eigenem Kanal Details/Transkript holen.
4. Themen-Regel prüfen, dann höchstens 1 Idee pro Kanal: Vorbild (Link, Aufrufe, Faktor), welcher Baustein, wie er in unser Prinzip passt, was anders ist. Lieber keine Idee als eine unpassende.
5. Nie kopieren: keine gleichen Titel, Bilder, Sounds, Figuren oder Marken. Was nicht gesehen wurde (nur Titel/Text ausgewertet), auch so vermerken.
6. Umsetzung nur als A/B (bestehende Version läuft weiter), höchstens 3 Kanäle pro Woche, damit die Wirkung messbar bleibt. In log/changes.md notieren. Bewertung ab ca. 5 Videos pro Gruppe, relativ zum eigenen Kanal-Median.
7. Kanäle, deren Messlatte noch läuft (Two Paths/Brain Weather bis 23.12., Which Is More bis 30.12.), bis dahin nicht verändern – nur Ideen notieren.
8. Ergebnis unten als «### <Datum>» anhängen.

9. Einmal pro Woche einen eigenen Short pro starkem Kanal (Einzelbilder) kritisch gegen die Nische prüfen: Optik, Lesbarkeit am Handy, freie untere 20 %, Fairness, Spannung bis zum Schluss. Grösste Schwäche als nächste A/B-Idee notieren.

## Beobachtete Kanäle
Stand 20.12.2026 (Median der letzten ~20 Shorts, öffentliche Zahlen):
| Eigener Kanal | Konkurrent | Median | Bemerkung |
|---|---|---|---|
| bounce | @RingEscapeLabs | 10'390 | junger Kanal (seit ~5.12.), nur «krumme» Ringzahlen um 2'000, Treffer auf den Takt |
| bounce / marble / kingdom | @BouncyPhysics | 38'675 | Glasboden / Klavier zerbricht als Uhr; nutzt Automarken (für uns tabu) |
| kingdom | @callit.colors | 515 | «Pick a color. Only 1 survives», kein Outlier ≥ 3× |
| country | @simuvers | 1'306 | «String Battle Royale» 2,6×; daneben @FlagRoyaleLab (Gefahren: Vortex, Stachelring) |
| pixelcut | @CutItGuessIt | 12'379 | nur Tiere, 18 s, «Comment the pixel count» |
| trackball | @FindTheBallGames | 330 | schwach; stärker in der Suche: @CanYouFollowIt3D (5 Cups, 3 Rounds), @PuzzleRelay (12 Cups) |
| spotit | @popkuiz.trivia | 30'673 | 6 s, 3 Spalten gleichzeitig, «Find the flipped» |
| twopaths | @BaderFilms-n8x | 12'784 | Strichfiguren, Selbstentwicklung, 16–30 s |
| brainweather | @dailymindset49 | 3'358 | Wettkampf der Charaktereigenschaften, Outlier bis 213× |
| marble | @3Dsugar | – | erst 2 Shorts |
| whichismore | – | – | in der Suche (letzter Monat) kein Short über 1'300 Aufrufe |

Technik-Hinweis: Am 20.12. lieferten alle TubeAlfred-Listen (Kanal-Shorts, Suche) überall 0 Aufrufe; die echten Zahlen kommen aus youtube_videos_batch (bis 50 IDs pro Abfrage). Die Suche mit type=shorts + sort=popularity + upload_date lieferte nichts; duration=under_three_mins + upload_date=month funktioniert.

## Ergebnisse

### 20.12.2026 (40 Abfragen; nur Titel, Beschreibung, Länge und Zahlen ausgewertet, die Videos selbst wurden NICHT gesehen)
| Kanal | Vorbild | Faktor | Baustein | Übertragung in unser Prinzip | Was anders ist |
|---|---|---|---|---|---|
| bounce | «Can the Ball Escape All 1960 Rings?» @RingEscapeLabs (youtube.com/shorts/V_uoNOUMNF8), 332'228, 45 s, 5.12. | 32× (dazu 13×, 7×, 5×, 4×) | Hunderte bis Tausende Ringe mit «krummer» Zahl, Treffer auf den Takt | Ringe-Modus mit sehr vielen dünnen Ringen (z. B. 173 statt 12–20), Zähler zählt sichtbar herunter | eigene Leucht-Optik, eigene Zahl je Folge, ehrliche Physik, eigene Töne |
| spotit | «Find the flipped … emoji challenge» @popkuiz.trivia (…/5lIG8QkjL3k, …/J3OW1EP9Nxw), 115'837 / 114'218, 6 s, 16./17.12. | 3,8× / 3,7× | Gleiches Emoji, eines ist gespiegelt oder gedreht; sehr kurz | Runden «eines ist gedreht/gespiegelt» statt «anderes Emoji» | 3 Runden nacheinander auf unseren Tasten, unser Timer, keine 3-Spalten-Ansicht |
| pixelcut | «Guess The Animal! Comment what you want next» @CutItGuessIt (…/3FzPsCNzXOI), 63'432, 18 s, 10.12. | 5,1× | Konkreter Kommentar-Auftrag: bei welcher Pixelzahl erkannt? | Outro/Titel fragt nach dem Schnitt, bei dem man es wusste | eigene Illustrationen statt Fotos, Schnitt- statt Pixelzahl |
| marble | «Eight Marbles, One Shattering Glass Floor: Who Lasts?» @BouncyPhysics (…/jtW6SzBpv84), 246'054, 35 s, 14.12. | 6,4× | Der Boden zerbricht sichtbar = eingebaute Uhr | Letzter Bahnabschnitt mit Glasplatten, die nach Treffern brechen | Rennen auf der Bahn bleibt, nur das Finale ändert sich |
| kingdom | «Which Planet Keeps Bouncing Past Neptune?» @BouncyPhysics (…/H0Hs4A_f4X0), 458'154, 35 s, 18.12. | 11,8× | Schauplatz wird laufend kleiner | Meer steigt, Insel schrumpft bis Jahr 1000 | Land, Farben, Königreiche bleiben; keine Planeten |
| country | – | – | «String Battle Royale» nur 2,6× | keine Idee (unter 3×) | |
| trackball | «Find It Under The Cup (EASY) #15» @FindTheBallGames, 1'223 | 3,7×, aber Median nur 330 | Stufen-Label im Titel | keine Idee: absolute Zahlen nicht besser als unsere | |
| whichismore | – | – | – | keine Idee (kein Outlier); Messlatte bis 30.12. | |
| twopaths | «1% Better vs 1% Worse, 365 days» @BaderFilms-n8x (…/WlaT45TsCxI), 43'732, 16 s, 14.12. | 3,4× | Zwei Figuren, 1 Gewohnheit, Tageszähler statt Geldbeträge | nur notiert: Messlatte bis 23.12. | Figuren und Szenen selbst gezeichnet |
| brainweather | «Motivation vs Ego vs Anger vs Obsession vs Discipline: Who Holds On the Longest?» @dailymindset49 (…/n6XBbXyhZT4), 715'255, 31 s, 11.12. | 213× (dazu 42×, 23×, 17×, 11×) | Charaktereigenschaften treten als Figuren gegeneinander an | nur notiert: Messlatte bis 23.12. | Thema Mindset passt, das Spielprinzip «Selbsttest» wäre aber neu → Nutzerentscheid am 23.12. (Alternative zu «Eyes Lie») |

Nicht passend (verworfen): Automarken- und Luxusmarken-Rennen (Marken), Fotos von Tieren (Stil), Messi vs Ronaldo (echte Personen), Planeten-Rennen (anderes Thema).

Gewählt für A/B ab 28.12. (nach Fable-Prüfung): bounce → Variante «rings», spotit → Variante «flip». Zurückgestellt: marble, kingdom (nach 27.12.). pixelcut: Baustein ist schon vorhanden.
