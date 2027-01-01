#!/usr/bin/env python3
"""Kleine Bilder fuer die App «Überblick»: Kanalbilder und Vorschaubilder der neuesten und besten Shorts. uebersicht_bilder.py neu.json ALT_bilder.json NEU_bilder.json"""
import base64, io, json, os, sys, urllib.request
from PIL import Image
d = json.load(open(sys.argv[1]))["kanaele"]; A = json.load(open(sys.argv[2])) if os.path.exists(sys.argv[2]) else {}
def hol(urls, w, h, q):
    for u in urls:
        try: b = Image.open(io.BytesIO(urllib.request.urlopen(u, timeout=20).read())).convert("RGB")
        except Exception: continue
        W, H = b.size; r = w / h
        x = min(W, int(H * r)); y = min(H, int(W / r)); b = b.crop(((W - x) // 2, (H - y) // 2, (W + x) // 2, (H + y) // 2)).resize((w, h), Image.LANCZOS)
        o = io.BytesIO(); b.save(o, "webp", quality=q, method=6); return base64.b64encode(o.getvalue()).decode()
K, V = {}, {}; ak, av = A.get("kanal", {}), A.get("video", {})
for k, c in d.items():
    K[k] = hol([c["bild"].replace("=s88", "=s176")], 112, 112, 72) or ak.get(k)
    vs = c["videos"]; n = vs[:5] + sorted(vs, key=lambda v: -v["aufrufe"])[:2]
    for v in n: V[v["id"]] = av.get(v["id"]) or hol([f"https://i.ytimg.com/vi/{v['id']}/{x}.jpg" for x in ("oardefault", "hqdefault")], 90, 160, 55)
json.dump(dict(kanal={k: v for k, v in K.items() if v}, video={k: v for k, v in V.items() if v}), open(sys.argv[3], "w"), separators=(",", ":")); print(len(K), len(V), os.path.getsize(sys.argv[3]))
