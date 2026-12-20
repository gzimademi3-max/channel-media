#!/usr/bin/env python3
"""Zuschauerbindung aus YouTube Studio auswerten.
  python3 retention.py kurve.csv --dauer 28
  python3 retention.py gut.csv schwach.csv --dauer 28,31
  python3 retention.py lang.csv --dauer 487 --ablauf ablauf.txt   (Zeilen wie "0:51 Group B")
Nach einer Idee von Jake Schincariol (MIT), neu geschrieben fuer Shorts und deutsche Zahlen."""
import argparse, csv, re, sys

def zeit(s):
    t = 0
    for x in s.split(":"): t = t * 60 + float(x)
    return t

def zahl(s):
    s = s.strip().replace("%", "").replace("\u00a0", "").replace("'", "").replace("’", "").strip()
    if re.fullmatch(r"\d+(:\d{2}){1,2}", s): return zeit(s)
    if "," in s and "." in s: s = s.replace(".", "").replace(",", ".") if s.rfind(",") > s.rfind(".") else s.replace(",", "")
    else: s = s.replace(",", ".")
    try: return float(s)
    except ValueError: return None

def laden(p):
    txt = open(p, encoding="utf-8-sig", errors="replace").read(); kopf = txt.split("\n", 1)[0]
    trenn = max(";\t,", key=kopf.count) if any(c in kopf for c in ";\t,") else ","
    z = [[zahl(c) for c in r] for r in csv.reader(txt.splitlines(), delimiter=trenn)]
    P = [(r[0], r[1]) for r in z if len(r) > 1 and r[0] is not None and r[1] is not None]
    uhr = bool(re.search(r"^\"?\d+:\d{2}", txt, re.M))
    if len(P) < 6: sys.exit(f"{p}: weniger als 6 lesbare Punkte. Spalten: {kopf[:120]}")
    P.sort()
    if max(y for _, y in P) <= 3: P = [(x, y * 100) for x, y in P]      # Anteile 0..1 statt Prozent
    return P, uhr

def bei(P, t):
    if t <= P[0][0]: return P[0][1]
    for (a, u), (b, v) in zip(P, P[1:]):
        if t <= b: return u + (v - u) * (t - a) / ((b - a) or 1)
    return P[-1][1]

def auswerten(p, dauer, ablauf):
    P, uhr = laden(p); mx = P[-1][0]
    if not uhr:                                                        # Achse in Prozent oder Anteilen -> Sekunden
        f = dauer / (1 if mx <= 1.01 else 100) if mx <= 100.5 and not (abs(mx - dauer) < 1.5 and dauer < 98) else 1
        P = [(x * f, y) for x, y in P]
    kurz = dauer <= 180; h = min(3 if kurz else 30, dauer / 3); start = P[0][1]; ein = start - bei(P, h); w = 1.5 if kurz else max(8, dauer / 40)
    print(f"\n{p}: {dauer:.0f} s, {'Short' if kurz else 'lang'}, {len(P)} Punkte")
    print(f"  Start {start:.0f} %, nach {h:.0f} s {bei(P, h):.0f} %, Mitte {bei(P, dauer / 2):.0f} %, Ende {P[-1][1]:.0f} %, Schnitt {sum(bei(P, dauer * (i + .5) / 200) for i in range(200)) / 200:.0f} %")
    print(f"  Einstieg: {ein:+.0f} Punkte verloren in den ersten {h:.0f} s")
    n = int((dauer - h) / (w / 3)); F = sorted(((bei(P, h + i * w / 3) - bei(P, min(dauer, h + i * w / 3 + w)), h + i * w / 3) for i in range(max(1, n - 2))), reverse=True)
    mittel = max(0, (bei(P, h) - P[-1][1]) / max(1e-9, dauer - h)) * w; G = []
    for d, t in F:
        if d > max(2, 1.8 * mittel) and all(abs(t - g[1]) >= w for g in G) and len(G) < 4: G.append((d, t))
    for d, t in sorted(G, key=lambda g: g[1]):
        was = [n for s, n in ablauf if s <= t + w / 2]; print(f"  Absprungstelle: -{d:.0f} Punkte bei {int(t // 60)}:{t % 60:04.1f} bis {int((t + w) // 60)}:{(t + w) % 60:04.1f}" + (f"  ({was[-1]})" if was else ""))
    if not G: print("  Keine einzelne Absprungstelle, der Verlust ist gleichmässig")
    print(f"  Grundverlust nach dem Einstieg: {mittel / w * (1 if kurz else 60):.1f} Punkte pro {'Sekunde' if kurz else 'Minute'}")
    return P, dauer

a = argparse.ArgumentParser(); a.add_argument("csv", nargs="+"); a.add_argument("--dauer", required=True); a.add_argument("--ablauf"); a = a.parse_args()
D = [zeit(x) for x in a.dauer.split(",")]; D = D * len(a.csv) if len(D) == 1 else D
if len(D) != len(a.csv): sys.exit("Anzahl Dauern passt nicht zur Anzahl Dateien")
A = sorted((zeit(m[1]), m[2].strip()) for m in (re.match(r"\s*([\d:]+)\s+(.+)", z) for z in open(a.ablauf, encoding="utf-8")) if m) if a.ablauf else []
R = [auswerten(p, d, A) for p, d in zip(a.csv, D)]
if len(R) > 1:
    print("\nVergleich (Bindung in %)\n  Stelle   " + "  ".join(p.split("/")[-1][:14].rjust(14) for p in a.csv))
    for q in (0, 5, 10, 25, 50, 75, 90, 100): print(f"  {q:3d} %    " + "  ".join(f"{bei(P, d * q / 100):14.0f}" for P, d in R))
