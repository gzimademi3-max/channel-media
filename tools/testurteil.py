#!/usr/bin/env python3
"""Sagt, ob das Ergebnis eines Tests klar oder noch knapp ist (Ergaenzung zur 4-Shorts-Regel, log/regeln.md Abschnitt 0).
  git fetch -q --depth 1 origin uebersicht; git show FETCH_HEAD:uebersicht.json > /tmp/u.json; python3 tools/testurteil.py /tmp/u.json
Nachgerechnet am 01.01.2027: «angesehen» schwankt innerhalb derselben Runde um rund 5 Punkte pro Short, der Schnitt aus 4 Shorts also um rund 2,6.
Liegt der Schnitt naeher an einer Grenze (56 oder 60) als ABSTAND, ist das Urteil Zufall: weitere Shorts bis 8, dann zaehlt der Schnitt wie in der Regel.
Aendert nichts. Entscheiden tut Gzim."""
import json, sys
GRENZEN, STREUUNG, MAX = (56, 60), 5.1, 8

def urteil(werte):
    n = len(werte)
    if n < 4: return "offen", f"erst {n} von 4 Werten"
    m = sum(werte) / n; u = "behalten" if m >= 60 else "verbessern" if m >= 56 else "wechseln"
    rand = 1.28 * STREUUNG / n ** .5                                           # 80-Prozent-Bereich
    if n < MAX and min(abs(m - g) for g in GRENZEN) < rand: return "knapp", f"Schnitt {m:.1f} (±{rand:.1f}) spricht fuer «{u}», ist aber zu nah an der Grenze: weitere Shorts bis {MAX}"
    return u, f"Schnitt {m:.1f} (±{rand:.1f}) aus {n}"

def werte(U, k, i):
    rs = U["runden"][k]; r = rs[i]; bis = rs[i + 1]["seit"] if i + 1 < len(rs) else "9"; m = [r["muster"]] if isinstance(r.get("muster"), str) else r.get("muster")
    return [v["an"] for v in sorted(U["kanaele"][k]["videos"], key=lambda v: v["am"]) if r["seit"] <= v["am"] < bis and v.get("an") and v["aufrufe"] >= 300 and (not m or any(x in v["titel"] for x in m))]

if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    U = json.load(open(sys.argv[1]))
    for k, rs in U["runden"].items():
        if k not in U["kanaele"] or not rs: continue
        r = rs[-1]; u, t = urteil(werte(U, k, len(rs) - 1)); print(f"{k:13}{'(entschieden) ' if r.get('ergebnis') else ''}{u.upper():11}{t}   | {r['was']}")
