"""20.12.2026 (Nutzer): geplante Shorts mit den Retention-Regeln neu rendern. Gleiche Folge (Index, Datum, Slot) -> gleicher Inhalt, nur harter Schnitt / Marble-Start.
Nutzung: python3 rr3.py /tmp/match.json [bis-Datum]  -> media/new/<datei>, Fortschritt in media/new/done.json"""
import json, sys, os, importlib
from multiprocessing import Pool
sys.path.insert(0, "tools"); sys.path.insert(0, ".")
import produce
R = os.path.dirname(os.path.abspath(__file__)); D = lambda p: json.load(open(os.path.join(R, p)))

def ep_for(e):
    ch = e["channel"]; base = os.path.basename(e["file"])[:-4]; stem, i = base.rsplit("_", 1); i = int(i)
    hm = e["date"][11:16]; s2 = produce.SLOT2.get(ch) == hm; s3 = hm in (produce.SLOT3.get(ch), produce.SLOT4.get(ch))
    if ch == "brainweather":
        src = {"brainweather": "data/brainweather.json", "brainweather_mid": "data/brainweather_mid.json", "brainweather_1pct": "data/brainweather_1pct_old.json"}[stem]
        return "brainweather", dict(D(src)[i])
    ep = {"n": i}
    if ch == "twopaths": ep["scenario"] = D("data/twopaths.json")[i]
    if ch == "whichismore": ep["set"] = D("data/whichismore.json")[i]
    return stem, dict(ep, date=e["date"][:10], slot2=s2, slot3=s3, slot4=hm == produce.SLOT4.get(ch))

def job(e):
    stem, ep = ep_for(e); out = os.path.join(R, "media/new", os.path.basename(e["file"]))
    if not os.path.exists(out):
        meta = importlib.import_module(stem).make(ep, out + ".part.mp4"); os.replace(out + ".part.mp4", out)
        if e.get("winner") and meta.get("winner") and meta["winner"] != e["winner"]: return e["file"], "SIEGER ANDERS " + meta["winner"]
    return e["file"], "ok"

if __name__ == "__main__":
    os.makedirs(os.path.join(R, "media/new"), exist_ok=True)
    todo = sorted(json.load(open(sys.argv[1])), key=lambda e: e["date"])
    if len(sys.argv) > 2: todo = [e for e in todo if e["date"] < sys.argv[2]]
    with Pool(3) as p:
        for f, st in p.imap(job, todo): print(f, st, flush=True)
