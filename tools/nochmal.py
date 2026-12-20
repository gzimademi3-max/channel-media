#!/usr/bin/env python3
"""Stellt einen schon geplanten oder veröffentlichten Short nochmals her (gleiche Nummer, gleiches Datum, gleicher Slot = gleiches Video), z. B. für Instagram.
  python3 tools/nochmal.py media/kingdom_relief_0003.mp4 ZIEL.mp4      Datei-Name wie in log/scheduled.json. Ändert weder state.json noch Manifest."""
import json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [R, R + "/tools"]; os.chdir(R)
import produce as P
def slot(e):
    ch, t, d = e["channel"], e["date"][11:16], e["date"][:10]
    return next((s for s, z in (("main", P.CH[ch][1]), ("slot2", P.SLOT2.get(ch)), ("slot3", P.SLOT3.get(ch)), ("slot4", P.SLOT4.get(ch))) if z == t), None)
def nochmal(datei, ziel):
    e = next(x for x in json.load(open("log/scheduled.json")) if x.get("file") == datei and x["channel"] != "instagram"); ch = e["channel"]; s = slot(e)
    if not s: sys.exit(f"Slot zu {e['date']} nicht erkannt")
    sk, n = re.match(r"media/(.+)_(\d+)\.mp4$", datei).groups(); mod = P.CH[ch][2]
    st = P.style_for(ch, e["date"][:10], s)
    if st and st[1] == sk: mod = st[0]
    elif sk != ch: 
        import importlib; mod = importlib.import_module(sk)
    ep = dict(P.episode(ch, int(n), s in ("slot2", "slot4")), date=e["date"][:10], slot2=s == "slot2", slot3=s in ("slot3", "slot4"), slot4=s == "slot4")
    m = mod.make(ep, os.path.abspath(ziel)); print(ch, e["date"], s, m["title"], "| geplant war:", e["title"])
if __name__ == "__main__": nochmal(sys.argv[1], sys.argv[2])
