#!/usr/bin/env python3
"""Schaetzt «angesehen / weggewischt» aus den Zahlen der YouTube-Schnittstelle, weil YouTube den Wert dort nicht liefert (Wunsch Gzim 27.12.2026).
Gelernt an 196 Shorts von 7 Kanaelen mit echtem Studio-Wert (Export 24.12.2026, seit 02.01.2027 privat, siehe tools/voll.py). Fehler im Test an unbekannten Shorts: im Mittel 2,1 Punkte, 9 von 10 unter 4,1; an einem ganz unbekannten Kanal 2,4 und 4,5.
Grenzen: nur ab 200 Aufrufen, erst rund 3 Tage nach dem Erscheinen (Verzug bei YouTube), Schaetzung statt Messwert. Entscheide am ersten Tag weiter mit Screenshot.
  weggewischt.py ZAHLEN.json [KANAL]      ZAHLEN = /tmp/kanal-daten/zahlen_voll/<Tag>.json, vorher python3 tools/voll.py holen"""
import csv, json, os, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import voll
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F = "ev b0 b1 b3 b4 b6 b8 bend dur apv like views".split()

def merkmale(z):
    ev, b0, b1, b3, b4, b6, b8, be, dur, apv, li, vw = np.asarray(z, float).T
    return np.c_[ev, ev ** 2, b0, ev * b0, b1 / b0, b3 / b0, b4 / b0, b6 / b4, b8 / b4, be / b0, dur, apv, li, np.log(vw)]

def lernen():
    L = list(csv.DictReader(open(voll.datei("weggewischt_echt.csv")))); A = merkmale([[r[k] for k in F] for r in L]); y = np.array([float(r["angesehen"]) for r in L]); m, s = A.mean(0), A.std(0) + 1e-9; B = (A - m) / s
    w = np.linalg.solve(B.T @ B + np.eye(B.shape[1]), B.T @ (y - y.mean())); return lambda z: float(((merkmale([z])[0] - m) / s) @ w + y.mean())

def zeile(v):
    a, b = v.get("analyse"), v.get("bindung"); d = re.match(r"PT(?:(\d+)M)?(?:(\d+)S)?", v["dauer"]); d = int(d[1] or 0) * 60 + int(d[2] or 0)
    if not a or not b or len(b) < 95 or a["views"] < 200 or not a.get("engagedViews") or not 5 < d <= 40: return None
    b = np.array(b)[:, 1]; f = lambda s: np.interp(s, np.linspace(0, 1, len(b)) * d, b); return [a["engagedViews"] / a["views"], b[0], f(1), f(3), f(4), f(6), f(8), b[-3], d, a["averageViewPercentage"] / 100, a["likes"] / a["views"] * 100, a["views"]]

if __name__ == "__main__":
    s = lernen(); Z = json.load(open(sys.argv[1]))["kanaele"]
    for ch, K in Z.items():
        if len(sys.argv) > 2 and ch != sys.argv[2]: continue
        for v in sorted(K["videos"], key=lambda v: v["am"], reverse=True):
            z = zeile(v)
            if z: print(ch, v["am"][:16], f"{min(95, max(5, s(z))):.0f} % angesehen (geschaetzt)", v["analyse"]["views"], v["titel"][:60], v["id"])
