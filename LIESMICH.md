# quickadoo.com, LIVE seit 24.12.2026 21:16 Uhr (mit anonymem Tageszaehler)
- Cloudflare Worker «wild-heart-0879», Datenbank D1 «quickadoo-zaehler» (Tabelle zaehler: tag = Raetselnummer, 1 = 24.12.2026; was; anzahl).
- Ereignisse: open, start, finish, share, practice, back (frueher schon fertig gespielt), back1 (davon am Vortag). Pro Geraet und Tag je hoechstens 1.
- Zahlen abfragen: SELECT * FROM zaehler ORDER BY tag, was (Cloudflare-Connector). Kein oeffentlicher Zugang.
- Zurueck zur Version ohne Zaehler: Worker-Version 14b0d000-fe41-4c1c-a1d2-07545af0fb43 wieder ausrollen (Dateien: Zweig quickadoo-live).
- Kopfzeilen (_headers): nosniff, Referrer-Policy, emoji.webp und fredoka.woff2 7 Tage Cache.
- 01.01.2027, 23:08: Version 82eda2c5-b2c7-4c93-89ff-30b1db6b84bb live (Ja von Gzim). Nur app.js geaendert: «Today's puzzle» in der Fusszeile wirkt auch waehrend der Uebung. Zurueck: Version fee5ccc2-2f18-4995-a659-108f2618976e ausrollen.
- Hochladen nur geaenderter Dateien: Pruefsumme = sha256(base64(Inhalt) + Endung ohne Punkt), erste 32 Zeichen. Vor neuer Fassung tools/knopftest/quickadoo.py (main) laufen lassen.
