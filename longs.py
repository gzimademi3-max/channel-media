"""GESPERRT seit 20.12.2026 17:09 (Nutzer: keine langen Videos, bis Abos da sind; produce.py MAX_LONG_DAY = 0). Früher: ENTSCHEID NUTZER 20.12.2026: nur noch 1 pro WOCHE (sonntags 15:00 UTC), Country und Kingdom im Wechsel.
Zuerst fertige Videos aus log/long_vorrat.json verwenden: python3 longs.py --vorrat zeigt, was wann hochzuladen ist; erst ohne Vorrat neu rendern.
python3 longs.py --plan 2026-12-27         -> fehlende Tage + vorgesehener Kanal
python3 longs.py --render 2026-12-20       -> rendert nach media/long/, Eintrag in log/long_manifest.json (ca. 10-15 Min, mit nohup starten)
python3 longs.py --payload DATE VIDEO_URL [THUMB_URL]  -> JSON für integrationSchedulePostTool (URLs aus uploadFromUrlTool)
python3 longs.py --done DATE VIDEO_URL     -> in log/long.json eintragen, Datei löschen
Kanäle wechseln sich ab (nie zweimal hintereinander derselbe). Neue Formate in ROTATION ergänzen."""
import datetime as dt, html, json, os, sys
R = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [R, os.path.join(R, "tools")]
import produce as P
ROTATION = ["country", "kingdom"]          # ab 20.12.; wechselt jede Woche
VOR = os.path.join(R, "log/long_vorrat.json")   # fertig gerendert, noch nicht geplant (weiter als 14 Tage weg)
LOG, MAN = os.path.join(R, "log/long.json"), os.path.join(R, "log/long_manifest.json")
THUMB_OK = {"kingdom", "trackball", "brainweather"}   # nur telefonisch verifizierte Kanäle dürfen eigene Vorschaubilder
K_TITLES = ["12 Kingdoms, 1 Island, 1,000 Years – Pick Your Color", "Which Kingdom Rules After 1,000 Years? 12 Start, Pick One",
            "I Simulated 12 Kingdoms For 1,000 Years – Who Survives?", "1,000 Years Of War On One Island – Choose Your Kingdom",
            "From 12 Kingdoms To One Empire? A 1,000-Year Simulation", "Rise And Fall: 12 Kingdoms Fight For One Island"]
rd = lambda p: json.load(open(p)) if os.path.exists(p) else []
wr = lambda p, d: json.dump(d, open(p, "w"), ensure_ascii=False, indent=1)
chan = lambda day: ROTATION[(dt.date.fromisoformat(day) - dt.date(2026, 12, 20)).days // 7 % len(ROTATION)]
sunday = lambda day: dt.date.fromisoformat(day).weekday() == 6
def guard(day, ch):
    if not sunday(day): sys.exit(f"{day} ist kein Sonntag – nur 1 langes Video pro Woche (Nutzer 20.12.2026)")
    if sum(e["date"].startswith(day) for e in rd(LOG)) >= P.MAX_LONG_DAY: sys.exit(f"{day}: schon {P.MAX_LONG_DAY} langes Video geplant – Obergrenze, abgebrochen")
    why = P.limit_hit(ch, day, rd(os.path.join(R, "log/scheduled.json")) + rd(LOG))
    if why: sys.exit(f"{day} {ch}: {why}")
def main():
    a = sys.argv[1:]
    if P.MAX_LONG_DAY < 1: sys.exit("KEINE langen Videos (Entscheid Nutzer 20.12.2026 17:09, bis Abos da sind). Nichts rendern, nichts planen.")
    if a[0] == "--plan":
        have = {e["date"][:10] for e in rd(LOG)}; d = dt.datetime.now(dt.timezone.utc).date() + dt.timedelta(days=1)
        while d.isoformat() <= a[1]:
            if sunday(d.isoformat()) and d.isoformat() not in have: print(d, chan(d.isoformat()), "– fertig in log/long_vorrat.json, NICHT neu rendern" if any(v["date"][:10] == d.isoformat() for v in rd(VOR)) else "")
            d += dt.timedelta(days=1)
    elif a[0] == "--vorrat":   # ohne Datum: Liste; mit DATE NEUE_URL: Payload; mit DATE NEUE_URL done: eintragen
        v = rd(VOR)
        if len(a) == 1:
            for e in v: print(e["date"][:10], e["channel"], e["title"], "| Datei zuerst neu hochladen (uploadFromUrlTool), sie wird 16 Tage nach dem ersten Hochladen gelöscht:", e["path"])
            return
        e = next(x for x in v if x["date"][:10] == a[1]); guard(a[1], e["channel"]); e["path"] = a[2]; e["payload"]["postsAndComments"][0]["attachments"][0]["path"] = a[2]
        if len(a) > 3: wr(LOG, rd(LOG) + [{k: x for k, x in e.items() if k != "payload"}]); wr(VOR, [x for x in v if x["date"] != e["date"]]); print("eingetragen", e["title"])
        else: print(json.dumps([e["payload"]], ensure_ascii=False))
    elif a[0] == "--render":
        day = a[1]; ch = a[2] if len(a) > 2 else chan(day); guard(day, ch); no = sum(e["channel"] == ch for e in rd(LOG) + rd(VOR) + [m for m in rd(MAN) if m["date"][:10] != day]) + 1
        seed = 1000 * no + int(day[5:7]) * 31 + int(day[8:]); fn = f"media/long/{ch}_long_{no:02d}.mp4"; out = os.path.join(R, fn); os.makedirs(os.path.dirname(out), exist_ok=True)
        if ch == "country": import country_long_glow as L; m = L.meta(L.render(out, seed, no))
        else:
            import kingdom_long_relief as L; m = L.meta(L.render(out, seed)); m["title"] = K_TITLES[(no - 1) % len(K_TITLES)] + (f" #{no}" if no > len(K_TITLES) else "")
        mb = os.path.getsize(out) / 1e6
        if mb > 95: sys.exit(f"{fn}: {mb:.0f} MB, über 95 MB – nicht verwenden")
        wr(MAN, [x for x in rd(MAN) if x["date"][:10] != day] + [dict(m, channel=ch, integration=P.CH[ch][0], file=fn, date=f"{day}T15:00:00Z")]); print("FERTIG", fn, f"{mb:.0f} MB", m["title"])
    elif a[0] == "--payload":
        e = next(x for x in rd(MAN) if x["date"][:10] == a[1]); guard(a[1], e["channel"]); att = {"path": a[2]}
        if len(a) > 3 and e["channel"] in THUMB_OK: att["thumbnail"] = a[3]
        print(json.dumps([{"integrationId": e["integration"], "isPremium": False, "date": e["date"], "shortLink": False, "type": "schedule",
            "postsAndComments": [{"content": "".join(f"<p>{html.escape(l)}</p>" for l in e["description"].split("\n") if l.strip()), "attachments": [att]}],
            "settings": [{"key": "title", "value": e["title"]}, {"key": "type", "value": "public"}, {"key": "selfDeclaredMadeForKids", "value": "no"}, {"key": "tags", "value": [{"value": t, "label": t} for t in e["tags"]]}]}], ensure_ascii=False))
    elif a[0] == "--done":
        m = rd(MAN); e = next(x for x in m if x["date"][:10] == a[1]); wr(LOG, rd(LOG) + [{k: e[k] for k in ("channel", "file", "date", "title")} | {"path": a[2]} | ({"winner": e["winner"]} if e.get("winner") else {})]); wr(MAN, [x for x in m if x is not e])
        for f in (e["file"], e["file"].replace(".mp4", "_thumb.png")):
            if os.path.exists(os.path.join(R, f)): os.remove(os.path.join(R, f))
        print("eingetragen", e["title"])
if __name__ == "__main__": main()
