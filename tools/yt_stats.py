#!/usr/bin/env python3
"""Zahlen aller freigegebenen Kanaele holen (nur lesen): Aufrufe, Dauer, neue Abos und Zuschauerbindung pro Video. Laeuft in GitHub Actions. Ausgabe: JSON in ORDNER."""
import datetime as dt, json, os, sys, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ytapi as Y, voll
out = sys.argv[1]; tage = int(sys.argv[2]) if len(sys.argv) > 2 else 14; heute = dt.datetime.now(dt.timezone.utc); D = dict(stand=heute.isoformat()[:16], kanaele={}); os.makedirs(out, exist_ok=True)
def ana(H, **q): return Y.call("https://youtubeanalytics.googleapis.com/v2/reports?" + urllib.parse.urlencode(dict(ids="channel==MINE", startDate="2026-12-01", endDate=heute.date().isoformat(), **q)), head=H)
for ch in Y.KAN:
    if not Y.token(ch): print(ch, "kein Schluessel"); continue
    try: H, pl, me = Y.login(ch); V = [v for v in Y.letzte(H, pl) if v["status"]["privacyStatus"] == "public" and v["snippet"]["publishedAt"] >= (heute - dt.timedelta(days=tage)).isoformat()]
    except Y.Fehler as e: print(ch, "FEHLER", e); continue
    K = D["kanaele"][ch] = dict(abos=int(me["statistics"].get("subscriberCount", 0)), aufrufe=int(me["statistics"]["viewCount"]), videos=[]); A = {}; fehler = None
    if "yt-analytics" in me["scopes"] and V:
        for met in ("views,engagedViews,averageViewDuration,averageViewPercentage,likes,comments,subscribersGained", "views,averageViewDuration,averageViewPercentage,likes,comments,subscribersGained"):
            try: r = ana(H, metrics=met, dimensions="video", filters="video==" + ",".join(v["id"] for v in V), maxResults=200); n = [h["name"] for h in r["columnHeaders"]]; A = {z[0]: dict(zip(n[1:], z[1:])) for z in r.get("rows", [])}; fehler = None; break
            except Y.Fehler as e: fehler = str(e)
    for v in V:
        e = dict(id=v["id"], titel=v["snippet"]["title"], am=v["snippet"]["publishedAt"], aufrufe=int(v["statistics"].get("viewCount", 0)), likes=int(v["statistics"].get("likeCount", 0)), kommentare=int(v["statistics"].get("commentCount", 0)), dauer=v["contentDetails"]["duration"], analyse=A.get(v["id"]))
        if e["analyse"]:
            try: e["bindung"] = [[round(z[0], 2), round(z[1], 3)] for z in ana(H, metrics="audienceWatchRatio", dimensions="elapsedVideoTimeRatio", filters="video==" + v["id"]).get("rows", [])]
            except Y.Fehler as x: fehler = str(x)
        K["videos"].append(e)
    if "yt-analytics" in me["scopes"]:   # 21.12.: warum laeuft ein Kanal besser? Herkunft der Aufrufe und Tagesverlauf
        for nm, q in (("herkunft", dict(metrics="views,engagedViews", dimensions="insightTrafficSourceType")), ("tage", dict(metrics="views,engagedViews,averageViewPercentage,likes,shares,subscribersGained", dimensions="day")), ("teilen", dict(metrics="views,shares,subscribersGained", dimensions="video", filters="video==" + ",".join(v["id"] for v in V[:200]), maxResults=200))):
            try: r = ana(H, **q); n = [h["name"] for h in r["columnHeaders"]]; K[nm] = [dict(zip(n, z)) for z in r.get("rows", [])]
            except Exception as x: K[nm + "_fehler"] = str(x)[:200]
    K["fehler"] = fehler; print(ch, "Abos", K["abos"], "| Videos", len(V), "| mit Analyse", len(A), "| mit Kurve", sum(bool(e.get("bindung")) for e in K["videos"]), "|", fehler or "ok")
voll.ablegen(D, out, heute.date().isoformat())                # oeffentlich nur, was jeder sieht; der Rest verschluesselt
