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
