# 007_hook_spotit – Hooks für Spot It Fast (Start heute: 43 %)

*(Hinweis: `flip`-Test startet ab 28.12. – Spot It Fast ist mit 3178 Median bereits unser stärkster Kanal; dies sind nur Ideen für danach.)*

## 1. Diagnose (`gut_1` & `neu_1`, 10 fps)
- **Bild 1 (0,0 s):** Oben `FIND THE ODD ONE` + Cyan-Balken `4` (15 % Höhe), darunter sofort das volle 6x6-Emoji-Raster (55 % Höhe, z. B. Tomaten mit einem Apfel). Untere 20 % frei.
- **0,5 s / 1,0 s / 2,0 s:** Timer-Balken läuft flüssig herunter (`4 → 3 → 2`), Spieler sucht sofort.
- **Warum man wegwischt:** Kaum Abbruch – einziger kleiner Punkt: Bei sehr ähnlichen Emojis im 6x6-Raster sieht man auf den ersten Blick „nur rote Kreise“; in `hooks_erste_bilder.jpg` starten Spitzenreiter oft mit einer sehr klaren Einladungs-Zeile oder 2-Sekunden-Druck.

## 2. Drei Hooks (für nach dem `flip`-Test)

### Hook A – Pulsierendes „3s“-Dringlichkeits-Signal auf dem Timer
- **Bild 1 (0,0 s):** Wie `neu_1`, aber der Start-Timer von Runde 1 ist **3 Sekunden** (statt 4), der Balken leuchtet bereits beim Start leicht orange-cyan.
- **Bis 2,0 s:** `0,0–2,0 s`: Schnellerer Druck (`3 → 2 → 1`), man muss sofort losscannen; Auflösung schon bei `3,0 s`!
- **Offene Frage:** *Finde ich das Ding in nur 3 Sekunden?!*
- **Text im Bild:** `FIND IT IN 3S!` (oben, 4 Wörter).
- **Ton (0–1 s):** Knackiges, leicht schnelleres *Tick-Tick-Tick*.
- **Titel:** `3 Seconds To Spot It! Odd Emoji Out 👀 #shorts`

### Hook B – Kurzer Zoom-In auf eine Raster-Ecke → Pull-Back (0,4 s)
- **Bild 1 (0,0 s):** Erste 0,3 s zeigen einen kleinen 3x3-Ausschnitt groß (45 % Höhe), dann schnappt es bei `0,4 s` auf das volle 6x6-Raster auf.
- **Bis 2,0 s:** `0,4–2,0 s`: Normale Suche läuft sofort, Timer zählt ab `0,0 s`.
- **Offene Frage:** *War es in der Ecke oder woanders?*
- **Text im Bild:** `SHARP EYES ONLY:` (klein oben, 3 Wörter).
- **Ton (0–1 s):** Kurzes *Pop-Zoom* bei `0,3 s` + Sekundentick.
- **Titel:** `Sharp Eyes Test: Find The Odd Emoji 🔍 #shorts`

### Hook C – Direkter Vergleichs-Hint oben („1 IS FLIPPED“)
- **Bild 1 (0,0 s):** Im `flip`-Modus 6x6-Raster sofort ab Bild 1, oben statt allgemeinem `FIND THE ODD ONE` der präzise Hinweis: `1 IS UPSIDE DOWN` (oder `1 FACES LEFT`).
- **Bis 2,0 s:** `0,0–2,0 s`: Man sucht gezielt nach der Richtung, Timer läuft.
- **Offene Frage:** *Welches schaut in die andere Richtung?*
- **Text im Bild:** `1 FACES WRONG!` (oben, 3 Wörter).
- **Ton (0–1 s):** Klares Tick-Tock.
- **Titel:** `One Emoji Is Flipped – Spot It Fast 👀 #shorts`

## 3. Favorit & Sicherheit
**Favorit: Heute beibehalten + nach dem `flip`-Test Hook C (präziser Such-Hinweis)** – der heutige Einstieg liefert bereits 3178 Median-Aufrufe (7/8 Shorts ≥ 1500), daher nichts überstürzt ändern. **Sicherheit: hoch.**

## 4. Was unverändert bleibt
`spotit_glow`-Raster, 3 Runden, 0,9-s-Auflösung nach Runde 1 & 2, 41-Paar-Rotation.
