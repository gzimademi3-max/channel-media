#!/usr/bin/env python3
"""Laedt die Videos eines Lager-Tages direkt zu YouTube (privat mit Termin, YouTube veroeffentlicht selbst). Laeuft in GitHub Actions.
  python3 tools/yt_upload.py ORDNER [--nur kanal,kanal] [--pruefen]     ORDNER enthaelt plan.json und die mp4
Mehrfach startbar: Was auf dem Kanal schon liegt (gleicher Titel und gleicher Termin bzw. < 3 Tage alt), wird uebersprungen. Nur Kanaele, die laut lager/kanaele.json aktiv sind. Hoechstens 4 Videos pro Kanal und Tag."""
import argparse, collections, datetime as dt, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ytapi as Y
Z = lambda s: dt.datetime.fromisoformat(s.replace("Z", "+00:00")); MAX = 4

def hoch(H, j, f):
    v = open(f, "rb").read(); meta = dict(snippet=dict(title=j["title"], description=j["description"], tags=j.get("tags", []), categoryId=j.get("category", "24"), defaultLanguage="en"), status=dict(privacyStatus="private", publishAt=j["date"], selfDeclaredMadeForKids=False, embeddable=True))
    r, _ = Y.call("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status", json.dumps(meta).encode(), {**H, "Content-Type": "application/json; charset=UTF-8", "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(len(v))}, "POST", True)
    o = Y.call(r.headers["Location"], v, {**H, "Content-Type": "video/mp4"}, "PUT")
    if j.get("thumb"): Y.call("https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId=" + o["id"], open(os.path.join(os.path.dirname(f), j["thumb"]), "rb").read(), {**H, "Content-Type": "image/png"}, "POST")
    return o["id"], o["status"]

a = argparse.ArgumentParser(); a.add_argument("ordner"); a.add_argument("--nur", default=""); a.add_argument("--pruefen", action="store_true"); a = a.parse_args()
P = json.load(open(os.path.join(a.ordner, "plan.json"))); nur = [x for x in a.nur.split(",") if x]; G = collections.defaultdict(list); R = []; schlecht = 0; now = dt.datetime.now(dt.timezone.utc)
for j in sorted(P, key=lambda j: j["date"]): G[j["channel"]].append(j)
stopp = False
for ch, L in G.items():
    ab = Y.KAN[ch].get("aktiv_ab"); L = [j for j in L if j.get("sofort") or (ab and j["date"][:10] >= ab)]   # sofort = einzelnes Video trotz noch nicht umgestelltem Kanal
    if not L or (nur and ch not in nur): print(f"{ch}: nicht aktiv, uebersprungen"); continue
    try: H, pl, _ = Y.login(ch); da = Y.letzte(H, pl)
    except Y.Fehler as e: print(f"{ch}: FEHLER {e}"); schlecht += 1; continue
    wann = lambda v: v["status"].get("publishAt") or v["snippet"]["publishedAt"]; tag = collections.Counter(wann(v)[:10] for v in da)
    voll = False
    for j in L:
        if stopp or voll: R.append(dict(channel=ch, date=j["date"], title=j["title"], stand="FEHLER Limit erreicht, spaeter weiter")); schlecht += 1; continue
        alt = [v for v in da if v["snippet"]["title"] == j["title"] and (Z(wann(v)) == Z(j["date"]) or abs(Z(wann(v)) - Z(j["date"])) < dt.timedelta(days=3))]; e = dict(channel=ch, date=j["date"], title=j["title"]); f = os.path.join(a.ordner, j["file"])
        if alt: e.update(id=alt[0]["id"], stand="schon da")
        elif Z(j["date"]) < now + dt.timedelta(minutes=16): e["stand"] = "FEHLER zu spaet"
        elif tag[j["date"][:10]] >= MAX: e["stand"] = f"FEHLER Obergrenze {MAX} pro Tag"
        elif not os.path.exists(f): e["stand"] = "FEHLER Datei fehlt"
        elif a.pruefen: e["stand"] = "bereit"
        else:
            try: e["id"], s = hoch(H, j, f); e["stand"] = "hochgeladen" if s["privacyStatus"] == "private" and s.get("publishAt") else "FEHLER Termin nicht gesetzt"; tag[j["date"][:10]] += 1; time.sleep(2)
            except Y.Fehler as x: e["stand"] = f"FEHLER {x}"
                                                                          # 23.12. Schutzregel 0a.5: beim ersten Limit-Fehler aufhoeren
            if "stand" in e and e["stand"].startswith("FEHLER 429") or "quotaExceeded" in e["stand"]: stopp = True
            if "exceeded the number" in e["stand"] or "uploadLimitExceeded" in e["stand"]: voll = True
        schlecht += e["stand"].startswith("FEHLER"); R.append(e); print(ch, j["date"][11:16], e["stand"], e.get("id", ""), j["title"])
json.dump(R, open(os.path.join(a.ordner, "ergebnis.json"), "w"), ensure_ascii=False, indent=1); sys.exit(1 if schlecht else 0)
