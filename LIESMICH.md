# quickadoo.com, LIVE seit 24.12.2026 21:16 Uhr (mit anonymem Tageszaehler)
- Cloudflare Worker «wild-heart-0879», Datenbank D1 «quickadoo-zaehler» (Tabelle zaehler: tag = Raetselnummer, 1 = 24.12.2026; was; anzahl).
- Ereignisse: open, start, finish, share, practice, back (frueher schon fertig gespielt), back1 (davon am Vortag). Pro Geraet und Tag je hoechstens 1.
- Zahlen abfragen: SELECT * FROM zaehler ORDER BY tag, was (Cloudflare-Connector). Kein oeffentlicher Zugang.
- Zurueck zur Version ohne Zaehler: Worker-Version 14b0d000-fe41-4c1c-a1d2-07545af0fb43 wieder ausrollen (Dateien: Zweig quickadoo-live).
- Kopfzeilen (_headers): nosniff, Referrer-Policy, emoji.webp und fredoka.woff2 7 Tage Cache.
