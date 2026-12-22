#!/usr/bin/env python3
"""Prüfbogen für einen Short: python3 tools/pruefbogen.py video.mp4 [zielordner]
Erzeugt <name>_start.jpg (0-2 s, 10 Bilder/s), <name>_rest_N.jpg (ab 2 s, 4 Bilder/s)
und gibt Messwerte aus. Rote Linie = untere 20 % (frei halten). Anleitung: log/regie.md"""
import sys, os, subprocess, re
import cv2, numpy as np

def main(pfad, ziel="."):
    os.makedirs(ziel, exist_ok=True)
    name = os.path.splitext(os.path.basename(pfad))[0]
    cap = cv2.VideoCapture(pfad)
    if not cap.isOpened(): sys.exit("nicht lesbar: " + pfad)
    fps = cap.get(5) or 30
    start, rest, diffs, vor, i = [], [], [], None, 0
    while True:
        ok, b = cap.read()
        if not ok: break
        t = i / fps
        k = cv2.resize(b, (108, 192), interpolation=cv2.INTER_AREA)
        if vor is not None: diffs.append(float(cv2.absdiff(k, vor).mean()))
        vor = k
        if t < 2: nimm, liste, w = int(t*10) != int((i-1)/fps*10) or i == 0, start, 324
        else:     nimm, liste, w = int(t*4) != int((i-1)/fps*4), rest, 270
        if nimm:
            h = w*16//9
            s = cv2.resize(b, (w, h), interpolation=cv2.INTER_AREA)
            cv2.line(s, (0, int(h*.8)), (w, int(h*.8)), (0, 0, 255), 1)
            cv2.rectangle(s, (0, h-22), (74, h), (0, 0, 0), -1)
            cv2.putText(s, f"{t:.2f}s", (4, h-6), 0, .5, (255, 255, 255), 1, cv2.LINE_AA)
            liste.append(s)
        i += 1
    def bogen(bilder, spalten, datei):
        while len(bilder) % spalten: bilder.append(np.zeros_like(bilder[0]))
        cv2.imwrite(datei, np.vstack([np.hstack(bilder[j:j+spalten]) for j in range(0, len(bilder), spalten)]),
                    [cv2.IMWRITE_JPEG_QUALITY, 88])
        print("Bogen:", datei)
    if start: bogen(start, 5, f"{ziel}/{name}_start.jpg")
    for n in range(0, len(rest), 24): bogen(rest[n:n+24], 6, f"{ziel}/{name}_rest_{n//24+1}.jpg")
    d = np.array(diffs); f = int(round(fps))
    print(f"Länge {i/fps:.2f} s | Bewegung 0-2 s: {d[:2*f].mean():.2f} | Rest: {d[2*f:].mean():.2f}")
    # ruhige Strecken: mindestens 1 s fast ohne Änderung
    ruhig, a = d < 0.15, None
    for j, r in enumerate(list(ruhig) + [False]):
        if r and a is None: a = j
        if not r and a is not None:
            if j - a >= f: print(f"  STILLSTAND {a/fps:.1f}-{j/fps:.1f} s")
            a = None
    hell = np.where(d > 45)[0]
    if len(hell): print("  harte Bildsprünge bei:", ", ".join(f"{(x+1)/fps:.2f}" for x in hell[:12]), "s")
    e = subprocess.run(["ffmpeg", "-hide_banner", "-i", pfad, "-af", "ebur128=peak=true,silencedetect=n=-45dB:d=0.7",
                        "-vn", "-f", "null", "-"], capture_output=True, text=True).stderr
    I = re.findall(r"I:\s+(-?[\d.]+) LUFS", e); P = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)
    print("Ton:", f"{I[-1]} LUFS, Spitze {P[-1]} dBFS" if I and P else "KEINE TONSPUR")
    for x in re.findall(r"silence_(?:start|end): [\d.]+", e): print("  ", x)

if __name__ == "__main__":
    main(*sys.argv[1:3])
