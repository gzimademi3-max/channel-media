# 007_hook_country – Hooks für Pick A Country (Start heute: 42 %)

## 1. Diagnose (gut_1 & neu_1, 10 fps)
- **Bild 1 (0,0 s):** Oben kleine Flaggenreihe + `PICK A COUNTRY! Last one inside wins` (22 % Höhe), in der Mitte ein großer Ring (48 % Höhe) mit 12 gleich verteilten Flaggenkugeln.
- **0,5 s / 1,0 s / 2,0 s:** Die 12 Kugeln prallen 2 Sekunden lang im großen Ring herum; bei `1,9 s` wechselt der Text auf `12 LEFT` – noch keine Kugel ist ausgeschieden.
- **Warum man wegwischt:** Zu viele gleich große kleine Kugeln ohne klaren Fokus; in den ersten 2 s fehlt die unmittelbare Gefahr (erstes Aus erst bei ~2,8 s).

## 2. Drei Hooks (1 von 4 Shorts als Test, Spiel bleibt gleich)

### Hook A – Titelverteidiger („CHAMP“) groß im Duell-Fokus
- **Bild 1 (0,0 s):** Ring startet leicht gezoomt auf den `CHAMP` (Goldring, 20 % Höhe) und 2 nächste Rivalen im Gedränge am glühenden Rand. Oben Flaggenleiste bleibt klein.
- **Bis 2,0 s:** `0,0–1,0 s`: Der Champion wird hart an die rote Gefahrenlinie gedrückt und rettet sich knapp; `1,0–2,0 s`: Kamera zieht auf vollen Ring auf, eine andere Kugel fliegt bereits bei `1,5 s` raus!
- **Offene Frage:** *Fliegt der Titelverteidiger gleich raus?*
- **Text im Bild:** `CAN CHAMP SURVIVE?` (oben, 3 Wörter).
- **Ton (0–1 s):** Harter Billard-Aufprall + knisterndes Rand-Warnsummen.
- **Titel:** `Can Denmark Defend? 12 Flags In One Ring 🇩🇰 #shorts`

### Hook B – Enger Startring (Erstes Aus bei 1,3 s)
- **Bild 1 (0,0 s):** Der leuchtende Ring startet sichtbar enger (40 % statt 48 % Durchmesser) und pulsiert rot an einer Kante; 10–12 Kugeln prallen schon eng aufeinander.
- **Bis 2,0 s:** `0,0–1,3 s`: Sofortiger Druck am Rand, bei `1,3–1,5 s` fliegt bereits die erste Flagge mit Funken hinaus (`BRAZIL OUT!`).
- **Offene Frage:** *Welche Flagge erwischt es im ersten Chaos?*
- **Text im Bild:** `FIRST OUT IN 1S!` (klein oben, 4 Wörter).
- **Ton (0–1 s):** Schnelle Kollisions-Klacks + zischender Rauswurf-Whoosh bei `1,3 s`.
- **Titel:** `First Flag Out In 1 Second! World Cup 🇧🇷 #shorts`

### Hook C – „2 gegen 1“-Randklemme (echte Physik)
- **Bild 1 (0,0 s):** Alle Flaggenkugeln starten schon in voller Bewegung; eine bekannte Flagge (z. B. USA oder Deutschland) klemmt direkt zwischen zwei großen Kugeln am Rand.
- **Bis 2,0 s:** `0,0–1,2 s`: Entweder sie quetscht sich spektakulär raus oder fliegt knapp vor der Linie weg; der Ring schließt sich spürbar.
- **Offene Frage:** *Kommt meine Flagge aus dieser Klemme noch raus?*
- **Text im Bild:** keiner über dem Ring, nur oben `12 FLAGS • 1 SURVIVES` (4 Wörter).
- **Ton (0–1 s):** Dumpfes Quetsch-Brummen + klarer Abpraller-Klack.
- **Titel:** `12 Countries, Shrinking Ring – Pick Yours 🇩🇪 #shorts`

## 3. Favorit & Sicherheit
**Favorit: Hook B (Enger Startring, erstes Aus bei 1,3 s)** – greift exakt das größte Problem (2 s ohne Konsequenz) an, kostet minimalen Code-Aufwand und hält echte Länder + Turnierserie komplett sauber. **Sicherheit: hoch.**

## 4. Was unverändert bleibt
`country_glow`-Optik, echte Physik, `CHAMP`-Goldring, Turnier-Serie, 16,7-s-Schnitt.
