# 005_bounce – Cracking Rings & Tiny Ball Expression

## 1. Idee & Gefühl
Der Ball bekommt ein winziges, ausdrucksstarkes „Gesicht“ (kleine Augen-Punkte, die beim Aufprall kurz zusammenkneifen), und der äußerste Ring bekommt sichtbare **Haarrisse**, bevor er zerspringt – beim letzten Ring wackelt das Glas kurz und bricht erst nach einem „Fast-Abpraller“. Der Zuschauer fühlt die Wucht jedes Treffers und hält bei „Last Ring“ unwillkürlich die Luft an.

## 2. Ablauf (17,5 s)
- **0:00,0 (Erstes Bild):** Beleuchteter Ring-Tunnel (`bounce_glow`), der Ball prallt bereits ab Frame 1 mit Lichtschweif an den ersten Ring, ein kleiner Riss entsteht. Oben: `CAN 1 BALL ESCAPE 10 RINGS?`, unten `RINGS LEFT: 10`, untere 20 % frei.
- **0:00,0–0:13,0:** Echte Physik: Jeder Treffer lädt den aktiven Ring sichtbar auf (Riss-Leuchten), beim Bruch sprühen feine Funken.
- **0:13,0–0:16,2 (`LAST RING!`):** Der Ball prallt einmal knapp *neben* die Lücke (kurzer Schreck-Moment, Augen groß), dreht zurück und bricht durch.
- **0:16,2–0:17,5:** `ESCAPED! 34 BOUNCES`, harter Schnitt nach 1,3 s.

## 3. Aussehen & 8 Farbwelten
Leuchtende Neon-Ringe mit Riss-Textur und weichem Glow. **8 Farbwelten:** (1) Cyan/Mint `#22D3EE`, (2) Amber/Gold `#F59E0B`, (3) Magenta/Rosa `#EC4899`, (4) Smaragd/Lime `#34D399`, (5) Eisblau/Violett `#60A5FA`, (6) Korall/Orange `#FB7185`, (7) Indigo/Cyan `#818CF8`, (8) Gold/Weiß `#FDE047` (je auf `#060913`).

## 4. Ton
Melodisch aufsteigende *Ping/Glass*-Töne pro Abprall, scharfes *Knack* beim Ringbruch, kurzes tiefes *Wobble* beim Fast-Abpraller am letzten Ring.

## 5. Was anders ist als heute (und größte Wirkung)
- **Heute (`neu_1`/`gut_1`):** Sehr stark (Median 1324, Start 45 %), `rings`-Test startet ab 28.12.
- **Neu (größte Wirkung):** **Sichtbare Risse vor dem Bruch + kleine Ball-Augen** verstärken das Mitgefühl, ohne am Spielprinzip zu rütteln. *(Heute ist bereits top – nur nach `rings`-Test als 1/4-Slot-Idee.)*

## 6. Risiko
Ball-Augen könnten auf sehr schnellen/kleinen Bällen (`split`) unruhig wirken → nur bei Einzelball-Modi (`escape`/`grow`) einsetzen.

## 7. 10 Folgenideen
1. `Cracking Glass Rings – Can 1 Ball Escape? #shorts`
2. `So Close On The Last Ring! 10 Rings #shorts`
3. `Every Bounce Cracks The Glass – 12 Rings #shorts`
4. `1 Ball, 14 Cracking Rings – Will It Break Out? #shorts`
5. `Last Second Gap! 11 Neon Rings #shorts`
6. `The Ring Fought Back! 9 Rings Escape #shorts`
7. `Can It Crack All 13 Rings Before Stop? #shorts`
8. `Almost Trapped On Ring 1! #shorts`
9. `Every Bounce Leaves A Crack – 10 Rings #shorts`
10. `100% Full Or Crack First? Grow Mode #shorts`
