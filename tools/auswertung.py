#!/usr/bin/env python3
"""Regelkreis Shorts (Nutzer 20.12.2026: Shorts optimieren, mehr Aufrufe und Abos). Zahlen: ki-team anbinden, python3 tools/voll.py holen; python3 tools/auswertung.py /tmp/kanal-daten/zahlen_voll/<Tag>.json [ab-Zeit UTC]
Ohne ab-Zeit: neuer Stil (ab 19.12. 14:30 UTC) gegen frueher. Gezaehlt werden Shorts mit >= 80 ausgewerteten Aufrufen.
  Start     engagedViews/views: wer nicht sofort weiterwischt   -> Ziel >= 45 %: sonst erstes Bild / erste Sekunde testen
  Halten    Anteil bei 9 s geteilt durch Anteil bei 4 s          -> Ziel >= 75 %: sonst Mitte straffen
  Gesehen   durchschnittlich gesehener Anteil                    -> Ziel >= 70 %: sonst kuerzen
  Abos/1000                                                      -> Ziel >= 1.0: sonst Serien-/Wiederkomm-Grund testen"""
import json, re, statistics as S, sys
d = json.load(open(sys.argv[1]))
if not any("analyse" in v for c in d["kanaele"].values() for v in c["videos"]): sys.exit("In dieser Datei stehen nur die oeffentlichen Zahlen. Zuerst ki-team anbinden (add_repo), dann python3 tools/voll.py holen und /tmp/kanal-daten/zahlen_voll/<Tag>.json nehmen")
ab = sys.argv[2] if len(sys.argv) > 2 else "2026-12-19T14:30"
def sek(p): m = re.match(r"PT(?:(\d+)M)?(?:(\d+)S)?$", p or ""); return int(m[1] or 0) * 60 + int(m[2] or 0) if m else 0
def bei(b, t, L): return min(b, key=lambda p: abs(p[0] * L - t))[1]
def zeile(vs):
    A = [(x, x["analyse"], sek(x["dauer"])) for x in vs if x.get("analyse") and x["analyse"].get("views", 0) >= 80 and 0 < sek(x["dauer"]) < 100]
    if not A: return None
    v = sum(a["views"] for _, a, _ in A); h = [bei(x["bindung"], 9, L) / max(.01, bei(x["bindung"], 4, L)) for x, _, L in A if x.get("bindung") and L > 10]
    return dict(n=len(A), auf=S.median(x["aufrufe"] for x, _, _ in A), start=sum(a["engagedViews"] for _, a, _ in A) / v, halt=S.median(h) if h else None, ges=S.median(a["averageViewPercentage"] for _, a, _ in A) / 100, abo=1000 * sum(a["subscribersGained"] for _, a, _ in A) / v)
Z = dict(start=.45, halt=.75, ges=.70, abo=1.0); N = dict(start="erste Sekunde", halt="Mitte straffen", ges="kuerzen", abo="Grund zum Abonnieren")
for c, k in d["kanaele"].items():
    for nm, vs in (("alt", [x for x in k["videos"] if "2026-12-10" < x["am"] < ab]), ("NEU", [x for x in k["videos"] if x["am"] >= ab])):
        r = zeile(vs)
        if not r: print(f"{c:13}{nm} noch keine Auswertung"); continue
        q = {s: r[s] / z for s, z in Z.items() if r[s] is not None}; s = min(("start", "halt", "ges"), key=lambda s: q.get(s, 9)); s = s if q.get(s, 9) < 1 else "abo" if q["abo"] < 1 else None
        print(f"{c:13}{nm} n={r['n']:<3} Aufrufe {r['auf']:5.0f}  Start {r['start']:.0%}  Halten {'-' if r['halt'] is None else format(r['halt'], '.0%')}  Gesehen {r['ges']:.0%}  Abos/1000 {r['abo']:.2f}  -> {N[s] if s else 'alle Ziele erreicht'}" + ("  (zu wenig Videos)" if r["n"] < 5 else ""))
