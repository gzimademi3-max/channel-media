#!/usr/bin/env python3
"""Misst das Aussehen und Tempo von Shorts in Zahlen (Idee aus ECC «taste-distillation», eigener Code, 01.01.2027).
  messen A.mp4 B.mp4 ...                 Tabelle, mit --json DATEI auch als Datei
  vergleich stark/*.mp4 --gegen schwach/*.mp4   zwei Gruppen, zeigt nur Unterschiede, die groesser sind als die Streuung
Nur Dateien, die wir haben duerfen (eigene Videos, Aufnahmen von Gzim). Laedt nichts herunter, sendet nichts.
Die Zahlen beschreiben nur. Dass ein Merkmal Zuschauer bringt, zeigt erst ein Test (4-Shorts-Regel)."""
import json, os, sys
import cv2, numpy as np

NAMEN = dict(laenge="Laenge (s)", schnitte="Harte Bildwechsel", bew1="Bewegung 1. Sekunde", bew="Bewegung danach",
             hell="Helligkeit (0-100)", kontrast="Kontrast", farbe="Farbkraft", dunkel="Fast schwarz (%)")

def messen(pfad):
    cap = cv2.VideoCapture(pfad)
    if not cap.isOpened(): raise SystemExit("nicht lesbar: " + pfad)
    fps = cap.get(5) or 30; vor = None; D, H, L, K, C, S = [], [], [], [], [], []; i = 0; hv = None
    while True:
        ok, b = cap.read()
        if not ok: break
        k = cv2.resize(b, (90, 160), interpolation=cv2.INTER_AREA)
        h = cv2.calcHist([cv2.cvtColor(k, cv2.COLOR_BGR2HSV)], [0, 1, 2], None, [8, 4, 4], [0, 180, 0, 256, 0, 256]); cv2.normalize(h, h, 1, 0, cv2.NORM_L1)
        if vor is not None:
            D.append(float(cv2.absdiff(k, vor).mean())); H.append(float(np.abs(h - hv).sum() / 2))
        vor, hv = k, h
        if i % max(1, round(fps / 4)) == 0:                                    # 4 Bilder pro Sekunde reichen fuer Farben
            lab = cv2.cvtColor(k.astype(np.float32) / 255, cv2.COLOR_BGR2LAB); l = lab[..., 0]; c = np.hypot(lab[..., 1], lab[..., 2])
            L.append(float(np.median(l))); K.append(float(l.std())); C.append(float(np.median(c))); S.append(float((l < 10).mean() * 100))
        i += 1
    if i < 2: raise SystemExit("zu kurz: " + pfad)
    D, H = np.array(D), np.array(H); f = int(round(fps)); zeiten = []
    for j in range(len(D)):                                                    # Schnitt = Farbverteilung UND Bild springen, deutlich ueber der Umgebung
        a, e = max(0, j - 8), min(len(D), j + 9); um = np.delete(D[a:e], j - a); uh = np.delete(H[a:e], j - a)
        hart = H[j] > .30 and D[j] > 12 and D[j] > 3 * np.median(um) + 4 and H[j] > 3 * np.median(uh)
        weich = H[j] > .10 and D[j] > 20 and D[j] > 5 * np.median(um) + 4      # Schnitt in aehnlichen Farben
        if (hart or weich) and (not zeiten or (j + 1) / fps - zeiten[-1] > .2):
            zeiten.append((j + 1) / fps)
    r = lambda x: round(float(x), 1)
    return dict(datei=os.path.basename(pfad), laenge=r(i / fps), schnitte=len(zeiten), bew1=r(D[:f].mean()), bew=r(D[f:].mean()) if len(D) > f else 0.0,
                hell=r(np.median(L)), kontrast=r(np.median(K)), farbe=r(np.median(C)), dunkel=r(np.median(S)), schnittzeiten=[round(z, 2) for z in zeiten])

def tabelle(M):
    print(f"{'Datei':28}" + "".join(f"{k:>10}" for k in NAMEN))
    for m in M: print(f"{m['datei'][:27]:28}" + "".join(f"{m[k]:>10}" for k in NAMEN))

def vergleich(A, B):
    if min(len(A), len(B)) < 4: print("ACHTUNG: unter 4 Videos pro Gruppe, nur ein Hinweis")
    gefunden = 0
    for k, n in NAMEN.items():
        a, b = np.array([m[k] for m in A], float), np.array([m[k] for m in B], float)
        s = np.sqrt((a.var(ddof=1) / len(a) if len(a) > 1 else 0) + (b.var(ddof=1) / len(b) if len(b) > 1 else 0)); d = a.mean() - b.mean()
        klar = min(len(a), len(b)) >= 4 and abs(d) > 3 * s and abs(d) > .05 * max(abs(b.mean()), 1); gefunden += klar
        print(f"{n:22} {a.mean():7.1f} gegen {b.mean():7.1f}   {'DEUTLICH' if klar else 'im Zufallsbereich'}")
    print(f"{gefunden} deutliche Unterschiede. Das sind Ideen fuer einen Test, keine Beweise.")

if __name__ == "__main__":
    a = sys.argv[1:]; ziel = None
    if "--json" in a: i = a.index("--json"); ziel = a[i + 1]; del a[i:i + 2]
    if len(a) < 2 or a[0] not in ("messen", "vergleich"): sys.exit(__doc__)
    if a[0] == "messen": M = [messen(p) for p in a[1:]]; tabelle(M)
    else:
        if "--gegen" not in a: sys.exit(__doc__)
        i = a.index("--gegen"); A, B = [messen(p) for p in a[1:i]], [messen(p) for p in a[i + 1:]]
        if not A or not B: sys.exit(__doc__)
        M = A + B; vergleich(A, B)
    if ziel: json.dump(M, open(ziel, "w"), ensure_ascii=False, indent=1)
