# 005_spotit – Shy Odd-Emoji & Blinking Reveal

## 1. Idee & Gefühl
Das gesuchte abweichende Emoji im Raster bleibt während des Timers komplett fair und still – doch in den **0,9 Sekunden der Auflösung** zwinkert oder wackelt es kurz verlegen („erwischt!“), während alle anderen Kacheln kurz abdimmen. Der Zuschauer behält die volle Such-Konzentration und bekommt nach jeder Runde eine charmante Mini-Belohnung.

## 2. Ablauf (19,5 s)
- **0:00,0 (Erstes Bild):** 6x6-Raster (`spotit_glow`) komplett sichtbar ab Frame 1, oben `FIND THE ODD ONE` und laufender 4-s-Balken. Untere 20 % frei.
- **0:00,0–0:04,0:** Runde 1 (6x6), fairer Timer.
- **0:04,0–0:04,9 (0,9 s):** Alle anderen Kacheln dimmen ab, die gesuchte Kachel springt kurz hoch, wackelt verlegen (`CAUGHT IT!`).
- **0:04,9–0:10,8 & 0:10,8–0:18,2:** Runde 2 (8x8, 5 s + 0,9 s) und Runde 3 (10x10, 6 s + 0,9 s mit kleinem Extra-Wackler beim Kaninchen/Emoji).
- **0:18,2–0:19,5:** `HOW MANY? 1/3 2/3 3/3`, harter Schnitt nach 1,3 s.

## 3. Aussehen & 8 Farbwelten
`spotit_glow`-Kacheln mit weichem Schein. **8 Farbwelten:** (1) Violett `#2E1065`/`#38BDF8`, (2) Nachtblau `#0F172A`/`#FBBF24`, (3) Smaragd `#064E3B`/`#34D399`, (4) Weinrot `#3B0A1E`/`#FB7185`, (5) Indigo `#1E1B4B`/`#22D3EE`, (6) Graphit `#18181B`/`#F472B6`, (7) Tanne `#052E16`/`#A3E635`, (8) Marine `#0C192C`/`#FB923C`.

## 4. Ton
Knackiges *Tick-Tick* während der Suche, kurzes fröhliches *Boing/Pling* in der 0,9-s-Auflösung.

## 5. Was anders ist als heute (und größte Wirkung)
- **Heute (`neu_1`/`gut_1`):** Stärkster Kanal (Median 3178!), bereits nahe am Optimum (`0,9 s` Auflösung).
- **Neu (größte Wirkung):** Nur ein **kurzes Wackeln/Zwinkern des gefundenen Emojis** in der 0,9-s-Auflösung. *(Ehrliches Urteil: Heute ist schon so stark, dass man nichts Grundlegendes ändern sollte.)*

## 6. Risiko
Bewegung während der Suche würde das Spiel unfair machen → Animation strikt erst nach Ablauf des Timers (in den 0,9 s).

## 7. 10 Folgenideen
1. `3 Rounds, 3 Shy Emojis – Spot Them Fast 🔍 #shorts`
2. `Find The Different Emoji Before Zero ⏱️ #shorts`
3. `6x6 To 10x10 – How Many Can You Spot? 👀 #shorts`
4. `Only Sharp Eyes Catch All 3 🔍 #shorts`
5. `One Emoji Is Facing Wrong – Find It 👀 #shorts`
6. `4 Seconds, 5 Seconds, 6 Seconds – Ready? ⏱️ #shorts`
7. `Spot The Tiny Difference – 3 Rounds 🔍 #shorts`
8. `Can You Beat Round 3 (10x10)? 👀 #shorts`
9. `Fast Eyes Challenge – 3 Odd Ones 🔍 #shorts`
10. `Find It Before The Bar Drops ⏱️ #shorts`
