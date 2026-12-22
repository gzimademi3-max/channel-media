# 007_hook_kingdom – Hooks für Pick A Kingdom (Start heute: 44 %)

## 1. Diagnose (gut_1 & neu_2, 10 fps)
- **Bild 1 (0,0 s):** In `neu_2` startet die Relief-Insel sofort (45 % Höhe) mit `PICK A COLOR! Biggest kingdom in year 1000 wins` + 6er-Rangliste oben (25 % Höhe).
- **0,5 s / 1,0 s / 2,0 s:** Die Grenzen flackern leicht, `NEW LEADER: MIRMARK` wechselt zu `GALORIA`; bei `1,9 s` überblendet kurz `PICK A COLOR!` mit `YEAR 230`.
- **Warum man wegwischt:** Starke Basis (44 %), aber oben stehen viele kleine Namen + Zahlen gleichzeitig (Rangliste + Banner), während in den ersten 2 s noch kein dramatisches Ereignis sichtbar ist.

## 2. Drei Hooks (1 von 4 Shorts als Test, Spiel bleibt gleich)

### Hook A – Erster Großangriff („GREAT GENERAL“) ab Sekunde 0,4
- **Bild 1 (0,0 s):** Relief-Insel bereits mitten im Jahr 200; keine volle 6er-Tabelle in den ersten 1,8 s, nur die Insel groß (52 % Höhe) und 1 klares Symbol auf dem kleinsten Reich.
- **Bis 2,0 s:** `0,4–1,6 s`: Ein `GREAT GENERAL` zündet sichtbar im kleinsten Reich – seine Farbe schießt explosionsartig in die Nachbarfarbe vor! Bei `1,8 s` blendet oben sauber die kompakte Rangliste ein (ohne Textüberlappung!).
- **Offene Frage:** *Übernimmt der Underdog jetzt die ganze Insel?*
- **Text im Bild:** `UNDERDOG STRIKES!` (klein oben, 2 Wörter).
- **Ton (0–1 s):** Kriegstrommel-Impuls + aufsteigendes Eroberungs-Rauschen.
- **Titel:** `6 Kingdoms, 1 Sudden Comeback – Pick A Color 👑 #shorts`

### Hook B – Fokus auf ein fast ausgelöschtes Reich („1 % LEFT“)
- **Bild 1 (0,0 s):** Die Karte startet an einem echten Punkt aus der Simulation, an dem ein Reich gerade auf einen winzigen Streifen gedrückt wird (blinkende Grenze).
- **Bis 2,0 s:** `0,0–1,4 s`: Der Streifen wächst durch eine plötzliche Gegenwelle wieder auf 15 % an, während alle anderen Grenzen bereits kämpfen.
- **Offene Frage:** *Überlebt diese Farbe oder fällt sie sofort?*
- **Text im Bild:** `CAN RED SURVIVE?` (klein oben, 3 Wörter).
- **Ton (0–1 s):** Tiefes Alarm-Brummen → heller Befreiungs-Akkord bei `1,2 s`.
- **Titel:** `Down To 1% – Can This Kingdom Survive? ⚔️ #shorts`

### Hook C – Klare 3-Farben-Spitze + sauberer Übergang bei 1,8 s
- **Bild 1 (0,0 s):** Insel wie `neu_2`, aber statt 6 kleiner Tabellenzeilen stehen in den ersten 2 s nur die Top-3-Balken groß genug zum Lesen über der Insel.
- **Bis 2,0 s:** `0,0–1,8 s`: Sofortiger Führungswechsel zwischen Platz 1 und 2 auf der Karte; bei `1,8 s` harter/sauberer Wechsel auf `YEAR 241` ohne Text-Kollision.
- **Offene Frage:** *Welche der Spitzenfarben hält bis Jahr 1000?*
- **Text im Bild:** `PICK A COLOR!` (oben, 3 Wörter).
- **Ton (0–1 s):** Knackiger Karten-Takt + Gong beim Führungswechsel.
- **Titel:** `6 Colors, 1 Island – Who Leads At Year 1000? 🗺️ #shorts`

## 3. Favorit & Sicherheit
**Favorit: Hook C (Sauberer 3-Balken-Start + Entfernen der 1,9-s-Textüberlappung)** – behält die Stärke von `neu_2` (beste Abo-Quote 1,11/1000, sofortige Action ohne Countdown), reduziert aber die visuelle Reizüberflutung oben. **Sicherheit: hoch.**

## 4. Was unverändert bleibt
`kingdom_relief`-Inseloptik, kein Countdown, Ereignis-Banner, echte Simulation, 16,3-s-Länge.
