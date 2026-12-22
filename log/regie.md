# REGIE – so werden neue Ideen, Hooks und Videoprüfungen gemacht (22.12.2026)

Übernommen aus der Arbeit von Antigravity (21./22.12.2026), damit es ohne ihn geht. Bei Widerspruch gilt log/regeln.md.
Status: Arbeitsweise, KEIN Beweis. Ob diese Ideen Aufrufe bringen, zeigen erst die Tests «HELL» und «FIGUREN-FORMAT». Danach Teil 5 nachführen und Widerlegtes hier streichen.

## 1. Neue Idee: immer in dieser Reihenfolge
1. **Diagnose zuerst.** Eigenes bestes und ein aktuelles Video mit `python3 tools/pruefbogen.py <video> <ordner>` ansehen. Aufschreiben: Was ist bei 0,0 / 0,5 / 1,0 / 2,0 s zu sehen? Wann passiert das erste Mal etwas mit Folgen? Dazu Start, Halten, Gesehen aus tools/auswertung.py.
2. **Ein Gefühl oder eine Lage aus dem Alltag** suchen, dann EIN greifbares Ding dafür (Schulden = Waage kippt, Perfektionismus = wackelnder Turm, sich beobachtet fühlen = Scheinwerfer). Kein Diagramm, keine Textliste.
3. **Mindestens drei verschiedene Ansätze**, nicht drei Varianten eines Ansatzes. Jeder ändert etwas anderes: Bildausschnitt, Zeitpunkt des ersten Ereignisses, Täuschung/Regel, Gegenstand.
4. Bewerten nach Wirkung, Aufwand, Risiko. Den Favoriten mit einem Satz begründen, der sich auf Zahlen oder die Hook-Studie stützt.
5. **Folgen-Probe:** Lassen sich 10 konkrete Folgen nennen (für 4 pro Tag 56)? Sonst verwerfen.

## 2. Hook-Karte (für jeden Ansatz ausfüllen)
| Feld | Vorgabe |
|---|---|
| Bild 1 (0,0 s) | EIN Hauptmotiv, 40–55 % der Bildhöhe, schon in Bewegung |
| Bis 2,0 s | was genau in welchem Moment passiert; erste Folge zwischen 0,3 und 1,5 s |
| Offene Frage | ein Satz, den der Zuschauer im Kopf hat («Fliegt der Titelverteidiger raus?») |
| Text im Bild | höchstens 4 Wörter, oben, nicht über dem Motiv |
| Ton 0–1 s | ein bestimmtes Geräusch, das zum Bild passt |
| Titel | stellt dieselbe Frage; stimmt nachweislich |
Muss der Zuschauer etwas auswählen (Farbe, Flagge), bleiben die ersten 0,8 s ohne Ausscheiden.
Muster: Gefahr sofort sichtbar · Regel mit Falle («Gold can lie») · grosse Zahl, die herunterzählt · Gegenstand in falscher Lage (Bus hochkant).

## 3. Regieplan für ein neues Format
Kernaussage in einem Satz → Hook-Karte → Szenen mit Zeit, Bild, Bewegung, Farben (Hex), Text, Ton → Schluss → warum bleibt man bis zum Ende → was ist anders als bei den anderen Kanälen → Risiko → 10 Folgen.
- Spannung und Entspannung müssen sich in Bild UND Ton unterscheiden (eng/zitternd/hart gegen weit/ruhig/warm).
- Der Aha-Moment muss ohne Text verständlich sein. Danach höchstens 3–4 s, und jede Szene zeigt Neues.
- Figuren: einfache Gesichter, die Blickrichtung zeigt das Gefühl. Gruppen unregelmässig, nie im Raster.
- Text als Block in höchstens 0,3 s einblenden, nicht Wort für Wort.
- Zahlen immer prüfen. Antigravitys Zahlen waren Vorschläge, keine Quellen.

## 4. Kritik eines fertigen Videos (Pflicht bei neuem Format oder geändertem Generator, nicht bei jeder Folge)
1. `tools/pruefbogen.py` laufen lassen, ALLE Bögen wirklich ansehen, bei Verdacht Einzelbilder in voller Grösse.
2. So prüfen, als hätte es jemand anderes gebaut: zuerst Fehler suchen, dann loben. Jeder Mangel mit Zeitpunkt, Grund und genauer Änderung.
   - Schrift am Rand abgeschnitten (auch beim kurzen Aufploppen und mit dem LÄNGSTEN Namen)? Zwei Texte übereinander beim Wechsel? Titelfläche kurz leer?
   - Etwas Wichtiges unter der roten Linie (untere 20 %)?
   - Sieht man, WARUM jemand ausscheidet? Hebt sich jede Farbe vom Grund ab (weiss auf hell)?
   - Verschwindet oder springt etwas? Vor der Meldung prüfen, ob es nur verdeckt ist.
   - Stillstand, greller Vollbild-Blitz, Warten ohne Neues?
3. Beantworten: An welcher Sekunde wischt man am ehesten weg, und warum?
4. Vergleich mit dem aktuellen Video des Kanals: besser, gleich oder schlechter?
5. Urteil: testen / erst ändern / verwerfen, dazu die EINE wichtigste Änderung und was unbedingt bleiben soll.
6. Bei einem ganz neuen Format zusätzlich ein unabhängiger Blick: eine frische Prüfung ohne Kenntnis der Absicht. Den Klang beurteilt der Nutzer; das Werkzeug misst nur Lautstärke, Spitzen und Stille.

## 5. Was davon belegt ist
| Erkenntnis | Stand |
|---|---|
| Frühes Ereignis, ein grosses Motiv, wenig Text oben | Beobachtung aus eigenen Starts und 636 fremden Shorts, Test läuft (HELL) |
| Helle Bühne statt dunkel | offen, Test läuft (Marble/Bounce 27.12., Kingdom/Country 30.12.) |
| Figuren mit Alltagslage | offen, je 1 Probevideo am 22.12., Prüfung 24.12. |
| Goldener Becher als Falle | offen, ab 30.12. |
| The Bounce Lab: «Ball wächst» wird seltener weggewischt als «Ringe ausbrechen» | belegt im alten Stil (Zahlen 22.12.): 51 % (10 Shorts, 49–54 %) gegen 61 % (14 Shorts, 54–72 %), Zufall praktisch ausgeschlossen; Median Aufrufe 1'428 gegen 1'304. Claude und Antigravity unabhängig |
| Two Paths: Alltagsthemen (Gym, Handy, Kaffee) besser als abstrakte Geldthemen | Hinweis: 58 % gegen 69 % weggewischt, nur 5 und 6 Shorts |
| Country: «Europe Battle Royale» besser als «World Flag Cup» | unsicher: 55 % gegen 63 %, 9 und 8 Shorts, kann Zufall sein |
| Marble verliert zwischen Sekunde 4 und 6 am meisten (22 Punkte) | gemessen, alter Stil. Dieser Knick kommt überall vor, bei Marble am stärksten. Früheres Aus läuft als Test (HELL) |

## 6. Vorrat an Ideen
Noch nicht gebaut: Brain Weather Turm (Perfektionismus) und Regiepläne 001_b_v2 bis e; Two Paths Tank, Brücke, Rucksack; Marble Glasbrücke; Country Titelverteidiger im Fokus; Kingdom kleinstes Reich greift an; Track The Ball Vorschau auf Level 3; Bounce Riss bei jedem Treffer; Spot It genauer Suchhinweis.
Die vollständigen Pläne liegen in log/regieplaene/.

## 7. Offene Kleinigkeit
country_glow.py: «… OUT!» ploppt mit 135 % auf. Lange Namen sind dadurch rund 0,1 s am Rand abgeschnitten (gemessen in der ersten hellen Fassung mit demselben Aufploppen; dort behoben). Nach dem HELL-Test von Country am 30.12. beheben, nicht mitten im Vergleich.
