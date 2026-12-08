# Statistik-Log (wird täglich vom Statistik-Check ergänzt)

## Aktuelle Erkenntnisse
- Start 09.12.2026: alle 5 Kanäle mit je 1 Short/Tag.
- Brain Weather: animierte Selbsttest-/Listen-Titel (#1 "Only 1% Of Men Can Do This" 1.2K, #3 "Signs You're In The 1%" 1.1K) liefen deutlich besser als #8–#14 (60–235 Aufrufe).

## Einträge

## Entscheid 08.12.2026
- Postiz-Plan erlaubt unbegrenzte Posts. Limit setzt nur YouTube (neue Kanäle, Spam-Regeln, Richtlinie zu repetitiven Inhalten).
- Ab Wochenproduktion 13.12.: JarWorld, Two Paths, Pick A Kingdom, Which Is More? auf 2 Shorts/Tag (zweiter Slot ca. 11:00–12:00 UTC), nur wenn Inhalte klar unterschiedlich sind (andere Biome/Szenarien/Kategorien, keine Doppel).
- Brain Weather bleibt bei 1/Tag, bis Views wieder steigen (#8–#14 nur 60–235 Views).
- Nach 2 Wochen Statistik prüfen: wo 2/Tag die Views pro Video halbiert, zurück auf 1.
- 08.12: Slot2 bereits geplant: twopaths 9.–15., whichismore 9.–15., jarworld+kingdom 9.–13. Wochenproduktion 13.12. muss slot2 ab 14.12. für jarworld+kingdom liefern, für twopaths+whichismore ab 16.12. Kingdom/JarWorld slot2 Titel variieren (keine Doppel-Titel mit slot1).

## Tool-Ideen (nur vorschlagen, wenn Zahlen es rechtfertigen – Nutzer entscheidet)
- YouTube-Analytics-Connector (Retention/Wegwisch-Rate) – wenn Views stagnieren und Ursache unklar.
- Rendern via GitHub Actions – wenn Produktion zu viel Nutzungslimit/Zeit braucht.
- Gratis-Voiceover (Kokoro/Piper) – wenn Simulationskanäle schwache Watchtime zeigen.
- Canva – erst bei langen Videos (Thumbnails).

## REGEL (Nutzer, 08.12.2026): Jedes Video eigenständig
Prinzip/Format eines Kanals bleibt, aber die Vorlage muss variieren, damit kein Video wie eine Kopie des vorherigen wirkt (Schutz vor "inauthentic/repetitive content").
Umsetzung:
- Pro Kanal mehrere Vorlagen (Farbschema, Layout, Schrift, Hintergrund, Intro/Hook, Outro, Musikstimmung, Kamerabewegung) – nie zweimal hintereinander dieselbe Kombination.
- Titel, Beschreibungen und Hook-Texte rotieren; Beschreibungen nicht als identischer Textbaustein.
- Wochenproduktion: pro Woche mindestens 1 neue Vorlagen-Variante pro Kanal in tools/*.py einbauen (in log/changes.md notieren).
- Inhalte selbst immer neu (keine wiederholten Szenarien/Quizfragen/Episoden).

## Entscheid 08.12.2026: Lange Videos (Nutzer: "tu es einfach", keine Vorschau nötig)
- Ab Wochenproduktion 13.12.: anhand der Zahlen entscheiden, ab dann 1 langes Video/Woche, Start mit Pick A Kingdom (z. B. 30–50 Königreiche, 5'000 Jahre, Bündnisse, Rangliste), bei Erfolg Two Paths dazu.
- 1920x1080, 8–12 Min (unverifizierte Kanäle max. 15 Min), Titel ohne #shorts, eigenes Thumbnail-Bild (1280x720 PNG) per uploadFromUrlTool als attachment-thumbnail.
- Datei < 95 MB halten (GitHub-Limit 100 MB): flache Grafik mit `-b:v 1M -maxrate 1.2M -bufsize 2M` o. ä.
- Stimme: gratis TTS (pip: kokoro oder piper) versuchen; falls Modell-Download blockiert → Text-Einblendungen statt Stimme.
- Rendern im Hintergrund mit langem Timeout oder in Teilen (Segmente rendern, mit ffmpeg concat zusammenfügen).
