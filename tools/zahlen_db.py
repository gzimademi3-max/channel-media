#!/usr/bin/env python3
"""Uebertraegt ALLE Tageszahlen von GitHub (Zweig yt-status, zahlen/<Tag>.json, taeglich 17:20 UTC) in log/videos.csv.
Dadurch stimmen die Werte nach 1/3/7 Tagen auch, wenn Claude nur mittwochs und sonntags laeuft. Mehrfach startbar.
  python3 tools/zahlen_db.py        danach: python3 tools/videodb.py --report"""
import datetime as dt, json, os, subprocess, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(R, "tools")); import videodb as V
ALT = {"trackball": ("trackball", "jarworld"), "spotit": ("spotit", "moneyfork")}
g = lambda *a: subprocess.run(["git", *a], cwd=R, capture_output=True, text=True, check=True).stdout
g("fetch", "-q", "origin", "+yt-status:refs/remotes/origin/yt-status")
P = [(V.parse(e["date"]), e) for f in ("scheduled", "long") for e in json.load(open(os.path.join(R, f"log/{f}.json"))) if e["date"][:2] == "20" and e["channel"] != "instagram"]
tage = sorted(x for x in g("ls-tree", "-r", "--name-only", "origin/yt-status").split() if x.startswith("zahlen/")); fehlt = set()
for t in tage:
    d = json.loads(g("show", "origin/yt-status:" + t)); now = dt.datetime.fromisoformat(d["stand"]).replace(tzinfo=dt.timezone.utc); S = []; n = 0; summe = 0
    for ch, k in d["kanaele"].items():
        for v in k["videos"]:
            am = V.parse(v["am"]); n += 1; summe += v["aufrufe"]
            c = sorted((abs(w - am), e["title"] != v["titel"], e["date"], e["channel"]) for w, e in P if e["channel"] in ALT.get(ch, (ch,)) and abs(w - am) < dt.timedelta(minutes=45))
            if c: S.append(dict(date=c[0][2], channel=c[0][3], views=v["aufrufe"], likes=v["likes"], comments=v["kommentare"]))
            else: fehlt.add((ch, v["am"], v["titel"]))
    if n and not summe: print(t, "ALLE WERTE 0 – uebersprungen"); continue
    print(t, f"{len(S)}/{n} zugeordnet", end=" – "); V.update(S, now)
    if any(k.get("fehler") for k in d["kanaele"].values()): print("  Fehler:", {c: k["fehler"] for c, k in d["kanaele"].items() if k.get("fehler")})
heute = dt.datetime.now(dt.timezone.utc).date(); da = {t[7:17] for t in tage}; luecke = [str(heute - dt.timedelta(days=i)) for i in range(1, 8) if str(heute - dt.timedelta(days=i)) not in da and str(heute - dt.timedelta(days=i)) >= "2026-12-20"]
if luecke: print("FEHLENDE TAGE (GitHub-Lauf ausgefallen):", luecke)
for x in sorted(fehlt, key=lambda x: x[1]): print("nicht zugeordnet:", *x)
