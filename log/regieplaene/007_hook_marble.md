# 007_hook_marble – Hooks für Pick A Marble (Start heute: 34 %)

## 1. Diagnose (gut_1 & neu_1, 10 fps)
- **Bild 1 (0,0 s):** Oben 2 Zeilen Text + 6er-Rangliste (15 % Höhe), darunter starten 6 mittelgroße Murmeln über einem dunklen Pin-Raster.
- **0,5 s / 1,0 s / 2,0 s:** Die Murmeln fallen gemächlich durch Pins; bis `2,0 s` scheidet niemand aus, alle 6 sehen gleich aus, kein konkretes Hindernis im Fokus.
- **Warum man wegwischt:** Zu viele kleine Elemente (6 Murmeln + 40 Pins + Rangliste), in den ersten 2 s passiert nichts Folgenreiches (erstes Aus erst bei ~5,5 s).

## 2. Drei Hooks (1 von 4 Shorts als Test, Spiel bleibt gleich)

### Hook A – Nahaufnahme auf das erste Engpass-Tor (Glasbrücke)
- **Bild 1 (0,0 s):** Stark herangezoomt auf die 6 Murmeln (je ~12 % Höhe) direkt vor einer schmalen, leuchtenden Glas-Brücke bei 55 % Bildhöhe; ein dicker Riss glüht bereits. Unten 20 % frei.
- **Bis 2,0 s:** `0,0–0,9 s`: Murmeln prallen auf das Glas, Risse breiten sich aus; `1,0–1,8 s`: Kamera zieht weich auf Gesamtansicht zurück, erste Murmel rutscht gefährlich an den Rand.
- **Offene Frage:** *Welche Murmel bricht durch oder fällt als Erste?*
- **Text im Bild:** `LAST PLACE DROPS!` (klein oben bei 10 % Höhe, 3 Wörter).
- **Ton (0–1 s):** Knackendes Glas-Knirschen + schneller Trommel-Roll.
- **Titel:** `Glass Trap Marble Race – Last Place Drops 🔮 #shorts`

### Hook B – Echte Vorschau auf das Foto-Finish (0,8 s) → Rücksprung
- **Bild 1 (0,0 s):** Kurzer 0,8-s-Blitz aus demselben Rennen: Zwei Murmeln (20 % Höhe groß) rasen Kopf-an-Kopf knapp vor der Ziellinie.
- **Bis 2,0 s:** `0,0–0,8 s`: Foto-Finish-Moment; `0,8–1,1 s`: schneller Rewind-Schnitt an den Start; `1,1–2,0 s`: Alle 6 Murmeln stürzen los.
- **Offene Frage:** *Wer von den beiden schafft es bis zu diesem Finale – und wer überholt?*
- **Text im Bild:** `WHO SURVIVES TO HERE?` (oben, 4 Wörter, nur `0,0–0,8 s`).
- **Ton (0–1 s):** Lautes Ziellinien-Rauschen → kurzer *Tape-Rewind*-Zisch.
- **Titel:** `Photo Finish! Can Your Marble Survive? 🏁 #shorts`

### Hook C – Führungs-Fokus (eine Kugel groß markiert)
- **Bild 1 (0,0 s):** 6 Murmeln stürzen eine steile Start-Rampe hinab; die führende Kugel trägt einen hellen Gold-Pfeil (18 % Fokusbereich), die letzte einen roten Warn-Ring.
- **Bis 2,0 s:** `0,0–1,0 s`: Die rote Warn-Kugel kollidiert hart mit einem Prellbock; `1,0–2,0 s`: Sie holt plötzlich auf und überholt zwei Kugeln.
- **Offene Frage:** *Kann der Letzte das noch drehen?*
- **Text im Bild:** `LAST PLACE IS OUT` (klein oben, 4 Wörter).
- **Ton (0–1 s):** Schnelles Kugel-Rollen + satter Prellbock-Dumpf.
- **Titel:** `Will The Last Marble Come Back? 🔴 #shorts`

## 3. Favorit & Sicherheit
**Favorit: Hook A (Nahaufnahme auf das erste Engpass-Tor)** – greift die Lehre der Hook-Studie auf (ein klares Hauptelement groß in der Mitte statt viele kleine Punkte) ohne verbotenen Text-Overlay. **Sicherheit: hoch.**

## 4. Was unverändert bleibt
`marble_glow`-Leuchtoptik, echte Physik ohne Manipulation, Rangliste ab Sekunde 2, 18-s-Länge.
